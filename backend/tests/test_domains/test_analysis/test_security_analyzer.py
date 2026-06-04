import pytest

from app.domains.analysis.security_analyzer import SecurityAnalyzer


class MockContentsService:
    def __init__(self, contents=None):
        self._contents = contents or {}

    async def get_file_tree(self, owner, name, branch="main"):
        return []

    async def read_file(self, owner, name, path, branch="main"):
        return self._contents.get(path)

    async def find_files(self, owner, name, patterns, branch="main"):
        return []


def make_blob(path: str, size: int = 1000) -> dict:
    return {"path": path, "type": "blob", "size": size}


@pytest.mark.asyncio
async def test_security_analyzer_returns_all_sections():
    """Given a repo tree, When analyze, Then returns all security sections."""
    tree = [
        make_blob("src/main.py"),
        make_blob("src/utils.py"),
        make_blob("README.md"),
    ]

    analyzer = SecurityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert "overall_score" in result
    assert "hardcoded_secrets" in result
    assert "secrets_count" in result
    assert "dangerous_patterns" in result
    assert "dependency_issues" in result
    assert "dependency_issues_count" in result
    assert "security_config" in result
    assert "has_security_issues" in result


@pytest.mark.asyncio
async def test_security_analyzer_empty_repo():
    """Given minimal repo, When analyze, Then no issues found."""
    tree = [make_blob("README.md")]

    analyzer = SecurityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["secrets_count"] == 0
    assert result["dangerous_patterns"]["total"] == 0
    assert result["dependency_issues_count"] == 0
    assert result["has_security_issues"] is False
    assert result["overall_score"] >= 80  # clean repo = high score


@pytest.mark.asyncio
async def test_security_analyzer_detects_secrets():
    """Given files with hardcoded secrets, When analyze, Then reports them."""
    contents = {
        "src/config.py": """
API_KEY = "sk-123456789012345678901234567890"
password = "super-secret-123"
""",
        ".env": """
GITHUB_TOKEN=ghp_123456789012345678901234567890123456
AWS_SECRET_ACCESS_KEY=wJalrXUt
""",
    }
    tree = [
        make_blob("src/config.py", 500),
        make_blob(".env", 200),
        make_blob("README.md", 100),
    ]

    analyzer = SecurityAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["secrets_count"] > 0
    assert result["has_security_issues"] is True


@pytest.mark.asyncio
async def test_security_analyzer_detects_dangerous_patterns():
    """Given code with dangerous functions, When analyze, Then reports them."""
    contents = {
        "src/main.py": """
def run_command(user_input):
    import os
    os.system(user_input)  # dangerous

def execute_code(code):
    eval(code)  # dangerous

def unsafe_sql(conn, user_id):
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")  # SQL injection
""",
    }
    tree = [
        make_blob("src/main.py", 500),
    ]

    analyzer = SecurityAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["dangerous_patterns"]["total"] > 0
    assert len(result["dangerous_patterns"]["high_risk"]) > 0
    assert result["has_security_issues"] is True


@pytest.mark.asyncio
async def test_security_analyzer_dependency_vulnerabilities():
    """Given package.json with known vulnerable deps, When analyze, Then reports issues."""
    import json
    pkg = {
        "name": "test",
        "dependencies": {
            "lodash": "^4.17.20",
            "axios": "^0.20.0",
        },
    }
    contents = {
        "package.json": json.dumps(pkg),
    }
    tree = [
        make_blob("package.json", 200),
    ]

    analyzer = SecurityAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["dependency_issues_count"] > 0
    assert len(result["dependency_issues"]) > 0
    assert result["has_security_issues"] is True


@pytest.mark.asyncio
async def test_security_analyzer_security_config():
    """Given repo with security config files, When analyze, Then reports them."""
    tree = [
        make_blob("SECURITY.md"),
        make_blob(".snyk"),
        make_blob("README.md"),
    ]

    analyzer = SecurityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["security_config"]["has_security_config"] is True
    assert result["security_config"]["files_found"] is not None


@pytest.mark.asyncio
async def test_security_analyzer_no_contents_service():
    """Given no contents service, When analyze, Then returns defaults without error."""
    analyzer = SecurityAnalyzer(contents_service=None)
    tree = [make_blob("src/main.py")]

    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert result["secrets_count"] == 0
    assert result["dangerous_patterns"]["total"] == 0
    assert result["overall_score"] >= 80
