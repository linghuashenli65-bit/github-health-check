import re
from collections import Counter
from typing import Any

from app.domains.github.contents_service import GitHubContentsService

# File extensions considered "source code" for deep analysis
SOURCE_EXTENSIONS: set[str] = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".kts",
    ".c", ".h", ".cpp", ".hpp", ".cc", ".cs", ".rb", ".php", ".swift",
    ".scala", ".vue", ".r", ".zig", ".ex", ".exs",
}

# Patterns indicating technical debt in comments
TECH_DEBT_PATTERNS: list[re.Pattern] = [
    re.compile(r"\bTODO\b", re.IGNORECASE),
    re.compile(r"\bFIXME\b", re.IGNORECASE),
    re.compile(r"\bHACK\b", re.IGNORECASE),
    re.compile(r"\bXXX\b"),
    re.compile(r"\bWORKAROUND\b", re.IGNORECASE),
    re.compile(r"\bTEMP\b", re.IGNORECASE),
]

# Dangerous function patterns for code quality (not security)
COMPLEXITY_PATTERNS: list[re.Pattern] = [
    re.compile(r"\bif\s*\(.*\)\s*\{"),
    re.compile(r"\belse\s+if\b"),
    re.compile(r"\bfor\s*\("),
    re.compile(r"\bwhile\s*\("),
    re.compile(r"\bcatch\s*\("),
    re.compile(r"\bcase\s+"),
    re.compile(r"\?.*:"),  # ternary
]

CONFIG_EXTENSIONS: set[str] = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".xml"}

# File size thresholds (bytes)
SMALL_FILE_BYTES = 5000      # ~100 lines
MEDIUM_FILE_BYTES = 25000    # ~500 lines
LARGE_FILE_BYTES = 100000    # ~2000 lines

DOC_DIR_PATTERNS = ["docs/", "documentation/", "wiki/"]

TEST_DIR_PATTERNS = ["test", "tests", "spec", "__tests__"]


class QualityAnalyzer:
    """Analyzes code quality metrics from a repository file tree and contents."""

    def __init__(self, contents_service: GitHubContentsService | None = None):
        self._contents = contents_service

    async def analyze(
        self, owner: str, name: str, branch: str, tree: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Run all quality analysis checks and return structured results."""
        blobs = [item for item in tree if item.get("type") == "blob"]
        dirs = self._compute_directories(tree)

        file_sizes = self._analyze_file_sizes(blobs)
        code_org = self._analyze_code_organization(blobs, dirs)
        language_dist = self._analyze_language_quality(blobs)

        # Deep content analysis on source files
        source_files = self._select_source_files(tree)
        content_issues = await self._analyze_source_contents(
            owner, name, branch, source_files
        )

        todos = content_issues.get("todos", [])
        complexity_hints = content_issues.get("complexity_hints", {})

        # Compute overall quality score (0-100)
        score = self._compute_quality_score(
            file_sizes=file_sizes,
            code_org=code_org,
            language_dist=language_dist,
            total_todos=len(todos),
            total_source=len(source_files),
        )

        return {
            "overall_score": score,
            "file_sizes": file_sizes,
            "code_organization": code_org,
            "language_quality": language_dist,
            "technical_debt": {
                "total_count": len(todos),
                "items": todos[:30],  # cap to avoid huge payload
                "by_pattern": self._count_by_pattern(todos),
            },
            "complexity_hints": complexity_hints,
            "total_source_files": len(source_files),
        }

    def _analyze_file_sizes(self, blobs: list[dict]) -> dict[str, Any]:
        """Analyze file size distribution."""
        small = medium = large = very_large = 0
        total_bytes = 0

        for blob in blobs:
            size = blob.get("size", 0) or 0
            total_bytes += size
            if size <= SMALL_FILE_BYTES:
                small += 1
            elif size <= MEDIUM_FILE_BYTES:
                medium += 1
            elif size <= LARGE_FILE_BYTES:
                large += 1
            else:
                very_large += 1

        return {
            "small_files": small,
            "medium_files": medium,
            "large_files": large,
            "very_large_files": very_large,
            "total_files": len(blobs),
            "total_size_bytes": total_bytes,
            "average_file_size_bytes": round(total_bytes / len(blobs), 1) if blobs else 0,
        }

    def _analyze_code_organization(
        self, blobs: list[dict], dirs: list[str]
    ) -> dict[str, Any]:
        """Analyze directory structure and file organization."""
        # Directory depth
        depths = [d.rstrip("/").count("/") for d in dirs if d]
        max_depth = max(depths) if depths else 0
        avg_depth = round(sum(depths) / len(depths), 1) if depths else 0

        # Files per directory
        dir_file_counts: Counter = Counter()
        for blob in blobs:
            path = blob.get("path", "")
            if "/" in path:
                parent = path.rsplit("/", 1)[0] + "/"
            else:
                parent = "/"
            dir_file_counts[parent] += 1

        crowded_dirs = [
            {"path": d, "file_count": c}
            for d, c in dir_file_counts.most_common(10) if c > 20
        ]

        # Detect test directory ratio
        test_dirs = [d for d in dirs if any(
            d.strip("/").split("/")[-1] in TEST_DIR_PATTERNS
            or d.strip("/").split("/")[0] in TEST_DIR_PATTERNS
            for p in TEST_DIR_PATTERNS
        )]
        test_files = sum(1 for b in blobs if any(
            b.get("path", "").startswith(td) for td in test_dirs
        ))

        return {
            "total_directories": len(dirs),
            "max_depth": max_depth,
            "average_depth": avg_depth,
            "crowded_directories": crowded_dirs,
            "test_directory_count": len(test_dirs),
            "test_file_count": test_files,
        }

    def _analyze_language_quality(self, blobs: list[dict]) -> dict[str, Any]:
        """Analyze source vs config file ratio."""
        source_count = 0
        config_count = 0
        for blob in blobs:
            path = blob.get("path", "")
            ext = self._get_ext(path)
            if ext in SOURCE_EXTENSIONS:
                source_count += 1
            elif ext in CONFIG_EXTENSIONS:
                config_count += 1

        return {
            "source_file_count": source_count,
            "config_file_count": config_count,
        }

    def _select_source_files(
        self, tree: list[dict[str, Any]], max_files: int = 25
    ) -> list[dict[str, Any]]:
        """Select source files for deep content analysis, prioritizing larger files."""
        candidates = []
        for item in tree:
            if item.get("type") != "blob":
                continue
            path = item.get("path", "")
            ext = self._get_ext(path)
            if ext in SOURCE_EXTENSIONS:
                candidates.append(item)

        # Sort by size descending, take top N
        candidates.sort(key=lambda x: x.get("size", 0) or 0, reverse=True)
        return candidates[:max_files]

    async def _analyze_source_contents(
        self, owner: str, name: str, branch: str, source_files: list[dict]
    ) -> dict[str, Any]:
        """Read source files and analyze content for quality metrics."""
        todos: list[dict] = []
        complexity_hints: dict[str, int] = {"high_complexity_files": 0}

        if not self._contents:
            return {"todos": todos, "complexity_hints": complexity_hints}

        for file_info in source_files:
            path = file_info.get("path", "")
            content = await self._contents.read_file(owner, name, path, branch)
            if not content:
                continue

            lines = content.split("\n")
            line_count = len(lines)

            # Find TODO/FIXME/HACK patterns
            for i, line in enumerate(lines, 1):
                for pattern in TECH_DEBT_PATTERNS:
                    if pattern.search(line):
                        todos.append({
                            "file": path,
                            "line": i,
                            "pattern": pattern.pattern.strip("\\b"),
                            "text": line.strip()[:120],
                        })
                        break

            # Complexity hints: count if file is very long or has many branches
            complexity_score = 0
            for pattern in COMPLEXITY_PATTERNS:
                matches = pattern.findall(content)
                complexity_score += len(matches)

            if line_count > 500 or complexity_score > 50:
                complexity_hints["high_complexity_files"] += 1

        return {"todos": todos, "complexity_hints": complexity_hints}

    def _count_by_pattern(self, items: list[dict]) -> dict[str, int]:
        """Count technical debt items by pattern type."""
        counts: Counter = Counter()
        for item in items:
            p = item.get("pattern", "UNKNOWN")
            counts[p.upper()] += 1
        return dict(counts)

    def _compute_quality_score(
        self,
        file_sizes: dict,
        code_org: dict,
        language_dist: dict,
        total_todos: int,
        total_source: int,
    ) -> int:
        """Compute an overall code quality score 0-100."""
        score = 70  # baseline

        # Penalize very large files
        very_large = file_sizes.get("very_large_files", 0)
        total = file_sizes.get("total_files", 1)
        if total > 0:
            pct_very_large = very_large / total
            score -= int(pct_very_large * 30)  # up to -30

        # Penalize crowded directories
        crowded = len(code_org.get("crowded_directories", []))
        score -= min(crowded * 5, 15)

        # Penalize TODOs/FIXMEs
        if total_source > 0:
            todo_density = total_todos / total_source
            score -= int(min(todo_density * 20, 15))

        # Reward test files
        test_files = code_org.get("test_file_count", 0)
        if test_files > 0:
            score += min(test_files // 5, 10)

        # Reward reasonable directory depth
        max_depth = code_org.get("max_depth", 0)
        if max_depth > 10:
            score -= 5
        elif max_depth <= 4:
            score += 5

        return max(0, min(100, score))

    @staticmethod
    def _get_ext(path: str) -> str:
        name = path.split("/")[-1]
        if "." not in name:
            return ""
        if name.startswith(".") and name.count(".") == 1:
            return ""
        _, ext = name.rsplit(".", 1)
        return f".{ext.lower()}"

    @staticmethod
    def _compute_directories(tree: list[dict]) -> list[str]:
        dirs: set[str] = set()
        for item in tree:
            path = item.get("path", "")
            if "/" in path:
                parts = path.split("/")
                for i in range(len(parts)):
                    dir_path = "/".join(parts[:i]) + "/"
                    if dir_path != "/":
                        dirs.add(dir_path)
        return sorted(dirs)
