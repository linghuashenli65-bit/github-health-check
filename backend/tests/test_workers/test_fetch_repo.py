import pytest
from httpx import AsyncClient, MockTransport, Response

from app.domains.github.service import GitHubService
from app.workers.tasks.fetch_repo import fetch_repo


@pytest.fixture
def mock_github_client():
    async def handler(request):
        return Response(200, json={
            "id": 12345,
            "name": "repo",
            "full_name": "owner/repo",
            "description": "Test repo description",
            "default_branch": "main",
            "stargazers_count": 50,
            "forks_count": 10,
            "subscribers_count": 5,
            "open_issues_count": 3,
            "language": "Python",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2024-06-01T00:00:00Z",
            "license": None,
        })

    return AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com")


@pytest.mark.asyncio
async def test_fetch_repo_returns_repo_info(mock_github_client):
    """Given a task context with task_id, When fetch_repo runs, Then it returns repo info."""
    updates = {}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates["status"] = status
        updates["progress"] = progress

    service = GitHubService(client=mock_github_client)
    ctx = {
        "update_status": update_status,
        "task_id": "test-123",
        "state": {},
        "github_service": service,
        "repo_url": "https://github.com/owner/repo",
    }
    result = await fetch_repo(ctx)
    assert result["status"] == "completed"
    assert result["repo_info"]["owner"] == "owner"
    assert result["repo_info"]["name"] == "repo"
    assert result["repo_info"]["stars"] == 50
    assert result["repo_info"]["forks"] == 10
