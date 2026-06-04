import json
import re
import tomllib
from collections import Counter
from typing import Any

from app.domains.github.contents_service import GitHubContentsService

# File extension -> language name mapping
EXTENSION_MAP: dict[str, str] = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cc": "C++",
    ".cs": "C#",
    ".rb": "Ruby",
    ".php": "PHP",
    ".swift": "Swift",
    ".scala": "Scala",
    ".vue": "Vue",
    ".r": "R",
    ".m": "Objective-C",
    ".mm": "Objective-C",
    ".zig": "Zig",
    ".ex": "Elixir",
    ".exs": "Elixir",
}

# Package manager detection
PACKAGE_MANAGER_FILES: dict[str, str] = {
    "requirements.txt": "pip",
    "Pipfile": "pipenv",
    "poetry.lock": "poetry",
    "pyproject.toml": "pip",
    "package.json": "npm",
    "yarn.lock": "yarn",
    "pnpm-lock.yaml": "pnpm",
    "go.mod": "go mod",
    "go.sum": "go mod",
    "Cargo.toml": "cargo",
    "Cargo.lock": "cargo",
    "Gemfile": "bundler",
    "composer.json": "composer",
}

# Build tool detection
BUILD_TOOL_FILES: dict[str, str] = {
    "Makefile": "make",
    "CMakeLists.txt": "cmake",
    "Cargo.toml": "cargo",
    "package.json": "npm scripts",
    "webpack.config.js": "webpack",
    "vite.config.ts": "vite",
    "vite.config.js": "vite",
    "next.config.js": "next.js",
    "next.config.ts": "next.js",
    "tsconfig.json": "TypeScript",
    "gradlew": "gradle",
    "mvnw": "maven",
}

# Test framework detection
TEST_FRAMEWORK_FILES: dict[str, str] = {
    "pytest.ini": "pytest",
    "pyproject.toml": "pytest",  # if contains [tool.pytest]
    "setup.cfg": "pytest",  # if contains [tool:pytest]
    "jest.config.js": "jest",
    "jest.config.ts": "jest",
    "jest.config.json": "jest",
    "vitest.config.ts": "vitest",
    "vitest.config.js": "vitest",
    "go.mod": "go test",
    "Cargo.toml": "cargo test",
    "Gemfile": "rspec",
    "spec/": "rspec",
    "build.gradle": "junit",
    "build.gradle.kts": "junit",
}

# CI/CD detection
CI_CD_PATTERNS: dict[str, str] = {
    ".github/workflows/*": "GitHub Actions",
    "Jenkinsfile": "Jenkins",
    ".gitlab-ci.yml": "GitLab CI",
    ".circleci/config.yml": "CircleCI",
    ".travis.yml": "Travis CI",
    "azure-pipelines.yml": "Azure Pipelines",
    "bitbucket-pipelines.yml": "Bitbucket Pipelines",
}

# Code style detection
CODE_STYLE_FILES: dict[str, str] = {
    ".eslintrc.js": "eslint",
    ".eslintrc.json": "eslint",
    ".eslintrc.yaml": "eslint",
    ".eslintrc.yml": "eslint",
    ".eslintrc": "eslint",
    ".prettierrc": "prettier",
    ".prettierrc.js": "prettier",
    ".prettierrc.json": "prettier",
    ".prettierrc.yaml": "prettier",
    "ruff.toml": "ruff",
    ".ruff.toml": "ruff",
    ".golangci.yml": "golangci-lint",
    ".golangci.yaml": "golangci-lint",
    ".rubocop.yml": "rubocop",
    ".rubocop.yaml": "rubocop",
    "tsconfig.json": "TypeScript strict",
    "tsconfig.ts": "TypeScript strict",
    "biome.json": "biome",
    "biome.jsonc": "biome",
}

# Framework detection from dependency names
FRAMEWORK_KEYWORDS: dict[str, str] = {
    "react": "React",
    "vue": "Vue.js",
    "@angular/core": "Angular",
    "next": "Next.js",
    "nuxt": "Nuxt.js",
    "svelte": "Svelte",
    "gatsby": "Gatsby",
    "django": "Django",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "tornado": "Tornado",
    "spring-boot": "Spring Boot",
    "spring": "Spring",
    "express": "Express",
    "gin": "Gin",
    "fiber": "Fiber",
    "echo": "Echo",
    "gorilla/mux": "Gorilla Mux",
    "rocket": "Rocket",
    "actix-web": "Actix-web",
    "axum": "Axum",
}

DOCUMENTATION_FILES = [
    "README.md", "CONTRIBUTING.md", "CHANGELOG.md",
    "CODE_OF_CONDUCT.md", "LICENSE", "LICENSE.txt", "LICENSE.md",
]


class RepoAnalyzer:
    """Analyzes a GitHub repository for tech stack and engineering standards."""

    def __init__(self, contents_service: GitHubContentsService):
        self._contents = contents_service

    async def analyze(self, owner: str, name: str, branch: str = "main") -> dict[str, Any]:
        tree = await self._contents.get_file_tree(owner, name, branch)
        if not tree:
            return {
                **self._empty_result(),
                "_tree": [],
            }

        return {
            "tech_stack": await self._analyze_tech_stack(owner, name, branch, tree),
            "engineering": await self._analyze_engineering(owner, name, branch, tree),
            "_tree": tree,
        }

    def _empty_result(self) -> dict[str, Any]:
        return {
            "tech_stack": self._empty_tech_stack(),
            "engineering": self._empty_engineering(),
        }

    def _empty_tech_stack(self) -> dict[str, Any]:
        return {
            "languages": {},
            "frameworks": [],
            "build_tools": [],
            "package_managers": [],
            "dependencies": {},
        }

    def _empty_engineering(self) -> dict[str, Any]:
        return {
            "test_framework": None,
            "test_coverage_tool": None,
            "has_readme": False,
            "has_contributing": False,
            "has_changelog": False,
            "has_code_of_conduct": False,
            "has_license": False,
            "ci_cd": [],
            "code_style": [],
            "has_dockerfile": False,
            "has_docker_compose": False,
            "has_docs_directory": False,
        }

    async def _analyze_tech_stack(
        self, owner: str, name: str, branch: str, tree: list[dict[str, Any]]
    ) -> dict[str, Any]:
        tech_stack = self._empty_tech_stack()

        # Detect languages from file extensions
        ext_counter: Counter = Counter()
        file_extensions = set()
        for item in tree:
            if item.get("type") != "blob":
                continue
            path = item.get("path", "")
            _ext = self._get_extension(path)
            if _ext:
                ext_counter[_ext] += 1
                file_extensions.add(_ext)

        total_ext_files = sum(ext_counter.values()) or 1
        for ext, count in ext_counter.most_common():
            lang = EXTENSION_MAP.get(ext)
            if lang:
                pct = round(count / total_ext_files * 100, 1)
                tech_stack["languages"][lang] = pct

        # Detect package managers from files
        paths = {item.get("path", "") for item in tree if item.get("type") == "blob"}
        for file_path, manager in PACKAGE_MANAGER_FILES.items():
            if file_path in paths:
                if manager not in tech_stack["package_managers"]:
                    tech_stack["package_managers"].append(manager)

        # Detect build tools from files
        for file_path, tool in BUILD_TOOL_FILES.items():
            if file_path in paths:
                if tool not in tech_stack["build_tools"]:
                    tech_stack["build_tools"].append(tool)

        # Read package.json for dependencies and framework detection
        if "package.json" in paths:
            content = await self._contents.read_file(owner, name, "package.json", branch)
            if content:
                deps = self._parse_package_json(content)
                tech_stack["dependencies"].update(deps)
                tech_stack["frameworks"] = self._detect_frameworks_from_deps(deps.get("dependencies", {}))

        # Read requirements.txt for Python deps
        if "requirements.txt" in paths:
            content = await self._contents.read_file(owner, name, "requirements.txt", branch)
            if content:
                deps = self._parse_requirements_txt(content)
                tech_stack["dependencies"]["python"] = deps
                tech_stack["frameworks"].extend(
                    self._detect_frameworks_from_deps({d: "" for d in deps})
                )

        # Detect frameworks from pyproject.toml
        if "pyproject.toml" in paths:
            content = await self._contents.read_file(owner, name, "pyproject.toml", branch)
            if content:
                deps = self._parse_pyproject_toml(content)
                tech_stack["frameworks"].extend(
                    self._detect_frameworks_from_deps({d: "" for d in deps})
                )

        return tech_stack

    async def _analyze_engineering(
        self, owner: str, name: str, branch: str, tree: list[dict[str, Any]]
    ) -> dict[str, Any]:
        engineering = self._empty_engineering()
        paths = [item.get("path", "") for item in tree if item.get("type") == "blob"]
        all_paths_set = set(paths)
        dirs = {self._parent_dir(p) for p in paths}

        # Documentation
        for doc_file in DOCUMENTATION_FILES:
            if doc_file in all_paths_set:
                key = f"has_{doc_file.replace('.md', '').replace('.txt', '').lower()}"
                if doc_file == "LICENSE" or doc_file.startswith("LICENSE."):
                    engineering["has_license"] = True
                else:
                    engineering[key] = True

        # License (LICENSE, LICENSE.txt, LICENSE.md)
        if any(p.startswith("LICENSE") for p in paths):
            engineering["has_license"] = True

        # Test framework
        for file_path, framework in TEST_FRAMEWORK_FILES.items():
            if file_path in all_paths_set:
                engineering["test_framework"] = framework
                break

        # Check for test directories
        if not engineering["test_framework"]:
            for d in dirs:
                if d.startswith("test") or "/test" in d:
                    engineering["test_framework"] = "unknown"
                    break

        # Test coverage tools
        coverage_files = {
            ".coveragerc": "coverage.py",
            "codecov.yml": "Codecov",
            "codecov.yaml": "Codecov",
            ".codecov.yml": "Codecov",
        }
        for cf, tool in coverage_files.items():
            if cf in all_paths_set:
                engineering["test_coverage_tool"] = tool
                break

        # CI/CD
        for pattern, ci_name in CI_CD_PATTERNS.items():
            for p in paths:
                if self._match_path(p, pattern):
                    if ci_name not in engineering["ci_cd"]:
                        engineering["ci_cd"].append(ci_name)

        # Code style
        for file_path, style_tool in CODE_STYLE_FILES.items():
            if file_path in all_paths_set:
                if style_tool not in engineering["code_style"]:
                    engineering["code_style"].append(style_tool)

        # Docker
        engineering["has_dockerfile"] = "Dockerfile" in all_paths_set
        engineering["has_docker_compose"] = (
            "docker-compose.yml" in all_paths_set
            or "docker-compose.yaml" in all_paths_set
            or "compose.yml" in all_paths_set
            or "compose.yaml" in all_paths_set
        )
        engineering["has_docs_directory"] = "docs/" in dirs

        return engineering

    @staticmethod
    def _get_extension(path: str) -> str:
        """Get file extension including dot."""
        name = path.split("/")[-1]
        if "." not in name:
            return ""
        if name.startswith(".") and name.count(".") == 1:
            return ""
        _, ext = name.rsplit(".", 1)
        return f".{ext.lower()}"

    @staticmethod
    def _parent_dir(path: str) -> str:
        if "/" not in path:
            return ""
        return path.rsplit("/", 1)[0] + "/"

    @staticmethod
    def _match_path(path: str, pattern: str) -> bool:
        """Match a file path against a glob-like pattern."""
        if "*" in pattern:
            prefix = pattern.replace("*", "")
            return path.startswith(prefix)
        return path == pattern

    @staticmethod
    def _parse_package_json(content: str) -> dict[str, list[str]]:
        """Parse package.json and extract dependencies."""
        result: dict[str, list[str]] = {"dependencies": []}
        try:
            data = json.loads(content)
            for dep_type in ("dependencies", "devDependencies", "peerDependencies"):
                deps = data.get(dep_type, {})
                result[dep_type] = [f"{k}@{v}" if v != "*" else k for k, v in deps.items()]
                result["dependencies"].extend(result.get(dep_type, []))
        except json.JSONDecodeError:
            pass
        return result

    @staticmethod
    def _parse_requirements_txt(content: str) -> list[str]:
        """Parse requirements.txt and extract package names."""
        deps = []
        for line in content.split("\n"):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue
            # Remove version specifiers
            pkg = re.split(r"[=<>!~]", line)[0].strip()
            if pkg:
                deps.append(pkg)
        return deps

    @staticmethod
    def _parse_pyproject_toml(content: str) -> list[str]:
        """Parse pyproject.toml dependencies using tomllib."""
        deps: list[str] = []
        try:
            data = tomllib.loads(content)
        except Exception:
            return deps

        # PEP 621: [project] dependencies and optional-dependencies
        project = data.get("project") or {}
        for dep in project.get("dependencies") or []:
            pkg = re.split(r"[=<>!~@\[\];]", dep)[0].strip()
            if pkg:
                deps.append(pkg)
        for group in (project.get("optional-dependencies") or {}).values():
            for dep in group:
                pkg = re.split(r"[=<>!~@\[\];]", dep)[0].strip()
                if pkg:
                    deps.append(pkg)

        # Poetry: [tool.poetry.dependencies]
        poetry = data.get("tool", {}).get("poetry", {})
        for name in (poetry.get("dependencies") or {}):
            if name != "python":
                deps.append(name)

        return deps

    @staticmethod
    def _detect_frameworks_from_deps(deps: dict[str, str]) -> list[str]:
        """Detect frameworks from dependency names."""
        frameworks = []
        for dep_name in deps:
            dep_lower = dep_name.lower()
            for keyword, framework in FRAMEWORK_KEYWORDS.items():
                if keyword in dep_lower or dep_lower.split("/")[-1] == keyword:
                    if framework not in frameworks:
                        frameworks.append(framework)
        return frameworks
