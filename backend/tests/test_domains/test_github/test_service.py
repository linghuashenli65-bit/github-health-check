import pytest
from httpx import AsyncClient, MockTransport, Response

from app.domains.github.service import (
    GitHubService,
    GitHubRepoNotFoundError,
    GitHubRateLimitError,
)


@pytest.mark.asyncio
async def test_fetch_repository_success():
    """Given a valid owner/repo, When fetch_repository, Then returns repo data."""
    async def handler(request):
        assert request.url.path == "/repos/owner/test-repo"
        return Response(200, json={
            "id": 12345,
            "name": "test-repo",
            "full_name": "owner/test-repo",
            "description": "A test repository",
            "default_branch": "main",
            "stargazers_count": 100,
            "forks_count": 20,
            "subscribers_count": 10,
            "open_issues_count": 5,
            "language": "Python",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
            "license": {"spdx_id": "MIT"},
        })

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubService(client=client)
        result = await service.fetch_repository("owner", "test-repo")
        assert result["name"] == "test-repo"
        assert result["stargazers_count"] == 100
        assert result["forks_count"] == 20
        assert result["description"] == "A test repository"


@pytest.mark.asyncio
async def test_fetch_repository_not_found():
    """Given a non-existent repo, When fetch_repository, Then raises GitHubRepoNotFoundError."""
    async def handler(request):
        return Response(404, json={"message": "Not Found"})

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubService(client=client)
        with pytest.raises(GitHubRepoNotFoundError, match="owner/bad-repo"):
            await service.fetch_repository("owner", "bad-repo")


@pytest.mark.asyncio
async def test_fetch_repository_rate_limited():
    """Given rate limited, When fetch_repository, Then raises GitHubRateLimitError."""
    async def handler(request):
        return Response(403, json={"message": "rate limit exceeded"})

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubService(client=client)
        with pytest.raises(GitHubRateLimitError):
            await service.fetch_repository("owner", "repo")


@pytest.mark.asyncio
async def test_fetch_community_metrics_success():
    """Given a valid repo, When fetch_community_metrics, Then returns community data."""
    repo_data = {
        "stargazers_count": 100,
        "forks_count": 20,
        "subscribers_count": 10,
        "open_issues_count": 8,
    }
    search_data = {"total_count": 3}

    async def handler(request):
        if "search/issues" in str(request.url):
            assert "owner%2Fmetrics-repo" in str(request.url)
            return Response(200, json=search_data)
        return Response(200, json=repo_data)

    async with AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com") as client:
        service = GitHubService(client=client)
        result = await service.fetch_community_metrics("owner", "metrics-repo")
        assert result["stars"] == 100
        assert result["forks"] == 20
        assert result["watchers"] == 10
        assert result["open_issues"] == 8
        assert result["open_prs"] == 3
        assert result["subscribers_count"] == 10
