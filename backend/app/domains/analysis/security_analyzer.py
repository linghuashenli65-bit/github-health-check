import re
from typing import Any

from app.domains.github.contents_service import GitHubContentsService

# File extensions considered source code for security scanning
SCAN_EXTENSIONS: set[str] = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".kts",
    ".c", ".h", ".cpp", ".hpp", ".cs", ".rb", ".php", ".swift",
    ".scala", ".vue", ".r", ".ex", ".exs",
}

# Also scan config files that might contain secrets
CONFIG_SCAN_EXTENSIONS: set[str] = {".env", ".ini", ".cfg", ".conf", ".yaml", ".yml", ".toml", ".json", ".xml"}

# Patterns for hardcoded secrets
SECRET_PATTERNS: list[re.Pattern] = [
    re.compile(r'(?:api[_-]?key|apikey)\s*[:=]\s*["\']?(?=[A-Za-z0-9]{16,})', re.IGNORECASE),
    re.compile(r'(?:secret|secret_key|api_secret)\s*[:=]\s*["\']?(?=[A-Za-z0-9]{16,})', re.IGNORECASE),
    re.compile(r'(?:password|passwd|pwd)\s*[:=]\s*["\'][^"\']+["\']', re.IGNORECASE),
    re.compile(r'(?:token|auth_token|access_token)\s*[:=]\s*["\']?(?=[A-Za-z0-9]{20,})', re.IGNORECASE),
    re.compile(r'(?:ssh[-_]?key|private[-_]?key)\s*[:=]\s*["\']', re.IGNORECASE),
    re.compile(r'(?:aws_access_key_id|aws_secret_access_key)\s*[:=]\s*["\']?', re.IGNORECASE),
    re.compile(r'(?:sk-[A-Za-z0-9]{20,})'),  # OpenAI API key pattern
    re.compile(r'(?:ghp_[A-Za-z0-9]{36,})'),  # GitHub PAT pattern
    re.compile(r'(?:gho_[A-Za-z0-9]{36,})'),  # GitHub OAuth pattern
]

# Dangerous functions / security risks
DANGEROUS_PATTERNS: list[dict[str, Any]] = [
    {"pattern": re.compile(r"\beval\s*\("), "type": "code_execution", "risk": "high", "description": "eval() allows arbitrary code execution"},
    {"pattern": re.compile(r"\bexec\s*\("), "type": "code_execution", "risk": "high", "description": "exec() allows arbitrary code execution"},
    {"pattern": re.compile(r"\bexecfile\s*\("), "type": "code_execution", "risk": "high", "description": "execfile() executes arbitrary code from file"},
    {"pattern": re.compile(r"\bcompile\s*\("), "type": "code_execution", "risk": "medium", "description": "compile() with untrusted input can lead to code execution"},
    {"pattern": re.compile(r"\b__import__\s*\("), "type": "code_execution", "risk": "medium", "description": "Dynamic import can load arbitrary modules"},
    {"pattern": re.compile(r"\bpickle\.loads?\s*\("), "type": "deserialization", "risk": "high", "description": "Unsafe deserialization with pickle"},
    {"pattern": re.compile(r"\byaml\.load\s*\("), "type": "deserialization", "risk": "high", "description": "yaml.load() without Loader can execute arbitrary code"},
    {"pattern": re.compile(r"\bShelve\.open\s*\("), "type": "deserialization", "risk": "medium", "description": "Shelve uses pickle for serialization"},
    {"pattern": re.compile(r"execute\s*\(\s*['\"]"), "type": "sql_injection", "risk": "high", "description": "Raw SQL execution - potential SQL injection"},
    {"pattern": re.compile(r"cursor\.execute\s*\(f"), "type": "sql_injection", "risk": "high", "description": "f-string in SQL query - SQL injection risk"},
    {"pattern": re.compile(r"\braw_sql\b"), "type": "sql_injection", "risk": "medium", "description": "Raw SQL usage detected"},
    {"pattern": re.compile(r"session\.execute\s*\(f"), "type": "sql_injection", "risk": "high", "description": "f-string in SQL query - SQL injection risk"},
    {"pattern": re.compile(r"\b.innerHTML\s*="), "type": "xss", "risk": "high", "description": "Direct innerHTML assignment - XSS risk"},
    {"pattern": re.compile(r"\bouterHTML\s*="), "type": "xss", "risk": "high", "description": "Direct outerHTML assignment - XSS risk"},
    {"pattern": re.compile(r"\bdangerouslySetInnerHTML\b"), "type": "xss", "risk": "medium", "description": "React dangerouslySetInnerHTML - XSS risk"},
    {"pattern": re.compile(r"\bsubprocess\.(call|Popen|run)\s*\("), "type": "command_injection", "risk": "high", "description": "subprocess call with shell=True risk"},
    {"pattern": re.compile(r"\bos\.system\s*\("), "type": "command_injection", "risk": "high", "description": "os.system() - command injection risk"},
    {"pattern": re.compile(r"\bos\.popen\s*\("), "type": "command_injection", "risk": "high", "description": "os.popen() - command injection risk"},
    {"pattern": re.compile(r"\bshell\s*=\s*True\b"), "type": "command_injection", "risk": "high", "description": "shell=True enables command injection"},
    {"pattern": re.compile(r"\bmd5\b"), "type": "weak_crypto", "risk": "medium", "description": "MD5 is cryptographically broken"},
    {"pattern": re.compile(r"\bsha1\b"), "type": "weak_crypto", "risk": "medium", "description": "SHA-1 is cryptographically weakened"},
    {"pattern": re.compile(r"\bDES3\b"), "type": "weak_crypto", "risk": "medium", "description": "3DES is deprecated"},
    {"pattern": re.compile(r"\bRC4\b"), "type": "weak_crypto", "risk": "medium", "description": "RC4 is cryptographically broken"},
    {"pattern": re.compile(r"ssl\.wrap_socket"), "type": "ssl_tls", "risk": "medium", "description": "Deprecated SSL context - use SSLContext instead"},
    {"pattern": re.compile(r"verify\s*=\s*False"), "type": "ssl_tls", "risk": "medium", "description": "SSL verification disabled"},
    {"pattern": re.compile(r"NO_SSL_VERIFICATION"), "type": "ssl_tls", "risk": "medium", "description": "SSL verification explicitly disabled"},
]

# Known vulnerable dependency patterns (simplified)
VULNERABLE_DEP_PATTERNS: dict[str, list[dict[str, Any]]] = {
    "lodash": [{"version_range": "<4.17.21", "cve": "CVE-2021-23337", "severity": "high"}],
    "axios": [{"version_range": "<0.21.1", "cve": "CVE-2020-28168", "severity": "medium"}],
    "minimist": [{"version_range": "<1.2.6", "cve": "CVE-2021-44906", "severity": "medium"}],
    "node-fetch": [{"version_range": "<2.6.7", "cve": "CVE-2022-0235", "severity": "medium"}],
    "follow-redirects": [{"version_range": "<1.14.8", "cve": "CVE-2022-0155", "severity": "high"}],
    "nth-check": [{"version_range": "<2.0.1", "cve": "CVE-2021-3803", "severity": "high"}],
    "underscore": [{"version_range": "<1.13.0-0", "cve": "CVE-2021-23358", "severity": "high"}],
    "request": [{"version_range": "*", "cve": "deprecated", "severity": "low"}],
    "colors": [{"version_range": "1.4.1", "cve": "CVE-2022-24785", "severity": "medium"}],
    "django": [{"version_range": "<3.2.18", "cve": "CVE-2023-31047", "severity": "high"}],
    "flask": [{"version_range": "<2.3.2", "cve": "CVE-2023-30861", "severity": "medium"}],
    "django-cors-headers": [{"version_range": "<3.14.0", "cve": "CVE-2023-31047", "severity": "medium"}],
}

SECURITY_CONFIG_INDICATORS: list[str] = [
    ".snyk", ".grype.yaml", "security.md", "SECURITY.md",
    ".codeql.yml", ".codeql.yaml", "codeql-config.yml",
    ".secretlintrc", ".secretlintrc.json",
    ".talismanrc", ".gitleaks.toml",
]

DEPENDENCY_FILES = ["package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod"]

DEP_VERSION_PATTERNS: dict[str, re.Pattern] = {
    "pip": re.compile(r"([a-zA-Z_][a-zA-Z0-9_.-]*)\s*[=<>!~]+\s*([0-9][A-Za-z0-9._*-]+)"),
}


class SecurityAnalyzer:
    """Analyzes a repository for security issues and risks."""

    def __init__(self, contents_service: GitHubContentsService | None = None):
        self._contents = contents_service

    async def analyze(
        self, owner: str, name: str, branch: str, tree: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Run all security analysis checks and return structured results."""
        blobs = [item for item in tree if item.get("type") == "blob"]
        paths = {b.get("path", "") for b in blobs}

        secrets = await self._scan_secrets(owner, name, branch, blobs)
        dangerous = await self._scan_dangerous_patterns(owner, name, branch, blobs)
        dep_issues = await self._check_dependency_vulnerabilities(
            owner, name, branch, paths
        )
        security_config = self._check_security_config(paths)

        # Compute overall security score (0-100)
        score = self._compute_security_score(
            secrets_count=len(secrets),
            high_risk_count=len([d for d in dangerous if d.get("risk") == "high"]),
            medium_risk_count=len([d for d in dangerous if d.get("risk") == "medium"]),
            dep_issues_count=len(dep_issues),
            has_security_config=security_config["has_security_config"],
        )

        return {
            "overall_score": score,
            "hardcoded_secrets": secrets[:20],
            "secrets_count": len(secrets),
            "dangerous_patterns": {
                "high_risk": [d for d in dangerous if d.get("risk") == "high"][:15],
                "medium_risk": [d for d in dangerous if d.get("risk") == "medium"][:15],
                "total": len(dangerous),
                "by_type": self._group_by_type(dangerous),
            },
            "dependency_issues": dep_issues[:20],
            "dependency_issues_count": len(dep_issues),
            "security_config": security_config,
            "has_security_issues": len(secrets) > 0 or len(dangerous) > 0 or len(dep_issues) > 0,
        }

    async def _scan_secrets(
        self, owner: str, name: str, branch: str, blobs: list[dict]
    ) -> list[dict]:
        """Scan files for hardcoded secrets."""
        findings: list[dict] = []

        if not self._contents:
            return findings

        # Select files to scan: environment files, config, and source
        scan_files = []
        for blob in blobs:
            path = blob.get("path", "")
            ext = self._get_ext(path)
            if ext in SCAN_EXTENSIONS or path.endswith(".env") or ".env." in path:
                scan_files.append(blob)
            elif ext in CONFIG_SCAN_EXTENSIONS:
                # Only scan config files that might have secrets
                name_lower = path.lower()
                if any(kw in name_lower for kw in ["secret", "credential", "config", "setting", "auth"]):
                    scan_files.append(blob)

        # Limit to most likely candidates
        scan_files = scan_files[:30]

        for file_info in scan_files:
            path = file_info.get("path", "")
            content = await self._contents.read_file(owner, name, path, branch)
            if not content:
                continue

            for pattern in SECRET_PATTERNS:
                for match in pattern.finditer(content):
                    findings.append({
                        "file": path,
                        "pattern": pattern.pattern[:40],
                        "type": "hardcoded_secret",
                        "severity": "high",
                    })
                    break  # one finding per file per pattern

        return findings

    async def _scan_dangerous_patterns(
        self, owner: str, name: str, branch: str, blobs: list[dict]
    ) -> list[dict]:
        """Scan source files for dangerous function usage."""
        findings: list[dict] = []

        if not self._contents:
            return findings

        # Select source files for scanning
        source_files = []
        for blob in blobs:
            path = blob.get("path", "")
            ext = self._get_ext(path)
            if ext in SCAN_EXTENSIONS:
                source_files.append(blob)

        source_files = source_files[:30]

        for file_info in source_files:
            path = file_info.get("path", "")
            content = await self._contents.read_file(owner, name, path, branch)
            if not content:
                continue

            for entry in DANGEROUS_PATTERNS:
                for match in entry["pattern"].finditer(content):
                    line_num = content[:match.start()].count("\n") + 1
                    findings.append({
                        "file": path,
                        "line": line_num,
                        "type": entry["type"],
                        "risk": entry["risk"],
                        "description": entry["description"],
                        "match": match.group()[:60],
                    })
                    break  # one per file per pattern

        return findings

    def _check_security_config(self, paths: set[str]) -> dict[str, Any]:
        """Check for security-related configuration files."""
        found = []
        for indicator in SECURITY_CONFIG_INDICATORS:
            if indicator in paths or indicator.lower() in {p.lower() for p in paths}:
                found.append(indicator)

        return {
            "has_security_config": len(found) > 0,
            "files_found": found,
        }

    async def _check_dependency_vulnerabilities(
        self, owner: str, name: str, branch: str, paths: set[str]
    ) -> list[dict]:
        """Check dependencies against known vulnerability database."""
        issues: list[dict] = []

        if not self._contents:
            return issues

        # Check package.json for npm dependencies
        if "package.json" in paths:
            content = await self._contents.read_file(owner, name, "package.json", branch)
            if content:
                npm_issues = self._check_npm_deps(content)
                issues.extend(npm_issues)

        # Check requirements.txt for Python dependencies
        if "requirements.txt" in paths:
            content = await self._contents.read_file(owner, name, "requirements.txt", branch)
            if content:
                pip_issues = self._check_pip_deps(content)
                issues.extend(pip_issues)

        return issues

    def _check_npm_deps(self, content: str) -> list[dict]:
        """Check npm dependencies from package.json content."""
        import json
        issues: list[dict] = []

        try:
            data = json.loads(content)
            for dep_type in ("dependencies", "devDependencies"):
                deps = data.get(dep_type, {})
                for name, version in deps.items():
                    for vuln_name, vulns in VULNERABLE_DEP_PATTERNS.items():
                        if vuln_name == name or vuln_name in name:
                            for vuln in vulns:
                                issues.append({
                                    "package": name,
                                    "current_version": version.strip("^~>=<"),
                                    "vulnerability": vuln["cve"],
                                    "severity": vuln["severity"],
                                    "type": "dependency",
                                })
        except json.JSONDecodeError:
            pass

        return issues

    def _check_pip_deps(self, content: str) -> list[dict]:
        """Check pip dependencies from requirements.txt content."""
        issues: list[dict] = []

        for line in content.split("\n"):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue

            match = DEP_VERSION_PATTERNS["pip"].match(line)
            if match:
                pkg_name = match.group(1).lower()
                version = match.group(2)
                for vuln_name, vulns in VULNERABLE_DEP_PATTERNS.items():
                    if vuln_name == pkg_name or vuln_name.split("/")[-1] == pkg_name:
                        for vuln in vulns:
                            issues.append({
                                "package": pkg_name,
                                "current_version": version,
                                "vulnerability": vuln["cve"],
                                "severity": vuln["severity"],
                                "type": "dependency",
                            })

        return issues

    def _compute_security_score(
        self,
        secrets_count: int,
        high_risk_count: int,
        medium_risk_count: int,
        dep_issues_count: int,
        has_security_config: bool,
    ) -> int:
        """Compute overall security score 0-100."""
        score = 85  # start high (no news is good news)

        score -= min(secrets_count * 10, 30)
        score -= min(high_risk_count * 8, 25)
        score -= min(medium_risk_count * 3, 15)
        score -= min(dep_issues_count * 5, 15)

        if has_security_config:
            score += 10

        return max(0, min(100, score))

    def _group_by_type(self, findings: list[dict]) -> dict[str, int]:
        """Group dangerous pattern findings by type."""
        from collections import Counter
        return dict(Counter(f.get("type", "unknown") for f in findings))

    @staticmethod
    def _get_ext(path: str) -> str:
        name = path.split("/")[-1]
        if "." not in name:
            return ""
        if name.startswith(".") and name.count(".") == 1:
            return ""
        _, ext = name.rsplit(".", 1)
        return f".{ext.lower()}"
