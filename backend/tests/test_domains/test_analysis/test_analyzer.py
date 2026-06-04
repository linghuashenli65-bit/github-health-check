import pytest

from app.domains.analysis.analyzer import RepoAnalyzer


class MockContentsService:
    """Mock GitHubContentsService that returns predefined file tree and contents."""

    def __init__(self, tree, contents=None):
        self._tree = tree
        self._contents = contents or {}

    async def get_file_tree(self, owner, name, branch="main"):
        return self._tree

    async def file_exists(self, owner, name, path, branch="main"):
        return path in {item["path"] for item in self._tree}

    async def read_file(self, owner, name, path, branch="main"):
        return self._contents.get(path)

    async def find_files(self, owner, name, patterns, branch="main"):
        matched = []
        for item in self._tree:
            for p in patterns:
                if p == item["path"] or (p.endswith("*") and item["path"].startswith(p[:-1])):
                    matched.append(item["path"])
                    break
        return matched


@pytest.mark.asyncio
async def test_analyze_python_project():
    """Given a Python project tree, When analyze, Then detects Python stack."""
    tree = [
        {"path": "src/main.py", "type": "blob"},
        {"path": "src/utils.py", "type": "blob"},
        {"path": "tests/test_main.py", "type": "blob"},
        {"path": "requirements.txt", "type": "blob"},
        {"path": "README.md", "type": "blob"},
        {"path": ".github/workflows/ci.yml", "type": "blob"},
        {"path": "Dockerfile", "type": "blob"},
        {"path": "pytest.ini", "type": "blob"},
        {"path": "ruff.toml", "type": "blob"},
    ]

    analyzer = RepoAnalyzer(MockContentsService(tree))
    result = await analyzer.analyze("owner", "repo")
    assert result["tech_stack"]["languages"]["Python"] > 0
    assert "pip" in result["tech_stack"]["package_managers"]
    assert result["engineering"]["has_readme"] is True
    assert result["engineering"]["test_framework"] == "pytest"
    assert "ruff" in result["engineering"]["code_style"]
    assert "GitHub Actions" in result["engineering"]["ci_cd"]
    assert result["engineering"]["has_dockerfile"] is True


@pytest.mark.asyncio
async def test_analyze_typescript_project():
    """Given a TypeScript project, When analyze, Then detects Node/TS stack."""
    contents = {
        "package.json": '{"name": "test", "dependencies": {"react": "^18", "next": "^14"}, "devDependencies": {"jest": "^29", "typescript": "^5"}}',
    }
    tree = [
        {"path": "src/index.ts", "type": "blob"},
        {"path": "src/App.tsx", "type": "blob"},
        {"path": "package.json", "type": "blob"},
        {"path": "tsconfig.json", "type": "blob"},
        {"path": "next.config.js", "type": "blob"},
        {"path": ".eslintrc.js", "type": "blob"},
        {"path": ".prettierrc", "type": "blob"},
        {"path": "jest.config.ts", "type": "blob"},
        {"path": "README.md", "type": "blob"},
    ]

    analyzer = RepoAnalyzer(MockContentsService(tree, contents))
    result = await analyzer.analyze("owner", "repo")
    ts_pct = result["tech_stack"]["languages"].get("TypeScript", 0)
    js_pct = result["tech_stack"]["languages"].get("JavaScript", 0)
    assert ts_pct > 0 or js_pct > 0
    assert "npm" in result["tech_stack"]["package_managers"]
    assert "react" in str(result["tech_stack"]["dependencies"])
    assert "jest" in result["engineering"]["test_framework"]
    assert "eslint" in result["engineering"]["code_style"]
    assert "prettier" in result["engineering"]["code_style"]


@pytest.mark.asyncio
async def test_analyze_empty_repo():
    """Given a minimal repo, When analyze, Then returns defaults without error."""
    tree = [
        {"path": "README.md", "type": "blob"},
    ]

    analyzer = RepoAnalyzer(MockContentsService(tree))
    result = await analyzer.analyze("owner", "repo")
    assert result["tech_stack"]["languages"] == {}
    assert result["tech_stack"]["frameworks"] == []
    assert result["engineering"]["has_readme"] is True
    assert result["engineering"]["ci_cd"] == []
