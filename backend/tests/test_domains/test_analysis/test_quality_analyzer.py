import pytest

from app.domains.analysis.quality_analyzer import QualityAnalyzer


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


def make_tree(path: str) -> dict:
    return {"path": path, "type": "tree"}


@pytest.mark.asyncio
async def test_quality_analyzer_returns_all_sections():
    """Given a repo tree with source files, When analyze, Then returns all quality sections."""
    tree = [
        make_blob("src/main.py", 2000),
        make_blob("src/utils.py", 1500),
        make_blob("src/helper.py", 300),
        make_blob("src/components/Button.tsx", 5000),
        make_blob("src/components/Card.tsx", 3000),
        make_blob("tests/test_main.py", 2000),
        make_blob("tests/test_utils.py", 1000),
        make_blob("README.md", 500),
        make_blob("package.json", 200),
    ]

    analyzer = QualityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    assert "overall_score" in result
    assert "file_sizes" in result
    assert "code_organization" in result
    assert "technical_debt" in result
    assert "total_source_files" in result
    assert result["total_source_files"] == 7  # .py + .tsx files


@pytest.mark.asyncio
async def test_quality_analyzer_file_sizes():
    """Given various file sizes, When analyze, Then categorizes correctly."""
    tree = [
        make_blob("small.py", 1000),          # small
        make_blob("medium.py", 15000),         # medium
        make_blob("large.py", 60000),          # large
        make_blob("very_large.py", 200000),    # very large
        make_blob("readme.md", 500),
    ]

    analyzer = QualityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)
    fs = result["file_sizes"]

    assert fs["small_files"] == 2   # small.py + readme.md
    assert fs["medium_files"] == 1
    assert fs["large_files"] == 1
    assert fs["very_large_files"] == 1
    assert fs["total_files"] == 5


@pytest.mark.asyncio
async def test_quality_analyzer_code_organization():
    """Given a nested directory structure, When analyze, Then reports depth and layout."""
    tree = [
        make_blob("src/main.py"),
        make_blob("src/utils/helpers.py"),
        make_blob("src/utils/parsers/parse.py"),
        make_blob("src/utils/parsers/lexer.py"),
        make_blob("tests/test_main.py"),
        make_blob("config/settings.py"),
    ]

    analyzer = QualityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)
    org = result["code_organization"]

    assert org["total_directories"] == 5  # src/, src/utils/, src/utils/parsers/, tests/, config/
    assert org["max_depth"] >= 2
    assert org["average_depth"] > 0


@pytest.mark.asyncio
async def test_quality_analyzer_detects_todo():
    """Given source files with TODOs, When analyze, Then reports technical debt."""
    contents = {
        "src/main.py": "# TODO: refactor this function\nimport os\n# FIXME: fix this bug\ndef foo():\n    pass\n# HACK: workaround\ndef bar():\n    pass\n",
    }
    tree = [
        make_blob("src/main.py", 500),
    ]

    analyzer = QualityAnalyzer(MockContentsService(contents))
    result = await analyzer.analyze("owner", "repo", "main", tree)
    debt = result["technical_debt"]

    assert debt["total_count"] == 3  # TODO, FIXME, HACK
    assert debt["by_pattern"].get("TODO", 0) == 1
    assert debt["by_pattern"].get("FIXME", 0) == 1
    assert debt["by_pattern"].get("HACK", 0) == 1


@pytest.mark.asyncio
async def test_quality_analyzer_empty_repo():
    """Given an empty tree, When analyze, Then returns defaults without errors."""
    analyzer = QualityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", [])

    assert result["overall_score"] >= 0
    assert result["file_sizes"]["total_files"] == 0
    assert result["technical_debt"]["total_count"] == 0
    assert result["total_source_files"] == 0


@pytest.mark.asyncio
async def test_quality_analyzer_score_with_crowded_dirs():
    """Given many files in one directory, When analyze, Then score reflects crowding."""
    tree = []
    for i in range(30):
        tree.append(make_blob(f"src/crowded/file_{i}.py", 500))
    tree.append(make_blob("README.md", 100))

    analyzer = QualityAnalyzer(MockContentsService())
    result = await analyzer.analyze("owner", "repo", "main", tree)

    # Should have at least one crowded directory
    assert len(result["code_organization"]["crowded_directories"]) >= 1
