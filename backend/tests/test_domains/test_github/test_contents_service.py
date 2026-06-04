import pytest
from httpx import AsyncClient, MockTransport, Response

from app.domains.github.contents_service import GitHubContentsService


@pytest.mark.asyncio
async def test_get_file_tree():
    """Given a repo, When get_file_tree, Then returns file paths."""
    async def handler(request):
        assert "git/trees/main?recursive=1" in str(request.url)
        return Response(200, json={
            "sha": "abc123",
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": "src/main.py", "type": "blob"},
                {"path": "package.json", "type": "blob"},
                {"path": ".github/workflows/ci.yml", "type": "blob"},
            ],
            "truncated": False,
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        files = await service.get_file_tree("owner", "repo")
        assert len(files) == 4
        assert {"path": "README.md", "type": "blob"} in files


@pytest.mark.asyncio
async def test_file_exists_found():
    """Given a repo with README.md, When file_exists('README.md'), Then returns True."""
    async def handler(request):
        return Response(200, json={
            "sha": "abc123",
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": "src/main.py", "type": "blob"},
            ],
            "truncated": False,
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        assert await service.file_exists("owner", "repo", "README.md") is True


@pytest.mark.asyncio
async def test_file_exists_not_found():
    """Given a repo without Makefile, When file_exists('Makefile'), Then returns False."""
    async def handler(request):
        return Response(200, json={
            "sha": "abc123",
            "tree": [
                {"path": "README.md", "type": "blob"},
            ],
            "truncated": False,
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        assert await service.file_exists("owner", "repo", "Makefile") is False


@pytest.mark.asyncio
async def test_read_file_success():
    """Given a repo with package.json, When read_file, Then returns decoded content."""
    async def handler(request):
        if "git/trees" in str(request.url):
            return Response(200, json={
                "sha": "abc123",
                "tree": [
                    {"path": "package.json", "type": "blob"},
                ],
                "truncated": False,
            })
        # Contents API returns base64 content
        import base64
        content = base64.b64encode(b'{"name": "test", "dependencies": {"react": "^18"}}').decode()
        return Response(200, json={
            "content": content,
            "encoding": "base64",
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        result = await service.read_file("owner", "repo", "package.json")
        assert result is not None
        assert "react" in result


@pytest.mark.asyncio
async def test_read_file_not_found():
    """Given a repo without a file, When read_file, Then returns None."""
    async def handler(request):
        if "git/trees" in str(request.url):
            return Response(200, json={"sha": "abc", "tree": [], "truncated": False})
        return Response(404, json={"message": "Not Found"})

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        result = await service.read_file("owner", "repo", "nonexistent.py")
        assert result is None


@pytest.mark.asyncio
async def test_find_files_matches_pattern():
    """Given a repo, When find_files with globs, Then matches correctly."""
    async def handler(request):
        return Response(200, json={
            "sha": "abc",
            "tree": [
                {"path": "README.md", "type": "blob"},
                {"path": ".github/workflows/ci.yml", "type": "blob"},
                {"path": ".github/workflows/deploy.yml", "type": "blob"},
                {"path": "src/test.py", "type": "blob"},
            ],
            "truncated": False,
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubContentsService(client=client)
        results = await service.find_files("owner", "repo", [".github/workflows/*"])
        assert len(results) == 2
        assert ".github/workflows/ci.yml" in results
        assert ".github/workflows/deploy.yml" in results
