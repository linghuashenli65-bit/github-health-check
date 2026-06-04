import pytest
from httpx import AsyncClient, MockTransport, Response
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.analysis.repository import AnalysisRepository
from app.domains.github.contents_service import GitHubContentsService
from app.domains.github.repository import GitHubRepository
from app.domains.github.service import GitHubService
from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report


@pytest.fixture
def mock_github_client():
    """Create a mock GitHub API client that returns fake repo data."""
    async def handler(request):
        return Response(200, json={
            "id": 12345,
            "name": "repo",
            "full_name": "owner/repo",
            "description": "Test repo",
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


@pytest.fixture
def mock_contents_client():
    """Create a mock client for GitHub Contents API."""
    async def handler(request):
        if "git/trees" in str(request.url):
            return Response(200, json={
                "sha": "abc",
                "tree": [
                    {"path": "src/main.py", "type": "blob"},
                    {"path": "README.md", "type": "blob"},
                ],
                "truncated": False,
            })
        return Response(200, json={"name": "test", "content": ""})

    return AsyncClient(transport=MockTransport(handler), base_url="https://api.github.com")


@pytest.mark.asyncio
async def test_fetch_repo_updates_task_status(mock_github_client):
    """Given a task context, When fetch_repo runs, Then it returns completed status."""
    updates = {}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates["status"] = status
        updates["progress"] = progress
        updates["current_step"] = current_step

    service = GitHubService(client=mock_github_client)
    ctx = {
        "update_status": update_status,
        "task_id": "test-123",
        "repo_url": "https://github.com/owner/repo",
        "github_service": service,
    }
    result = await fetch_repo(ctx)
    assert result["status"] == "completed"
    assert result["repo_info"]["owner"] == "owner"
    assert result["repo_info"]["name"] == "repo"
    assert result["repo_info"]["stars"] == 50


@pytest.mark.asyncio
async def test_full_pipeline_simulated(mock_github_client, mock_contents_client, engine):
    """Given a task ID, When the full pipeline runs sequentially, Then all steps complete."""
    state = {}
    updates = []

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates.append({"status": status, "progress": progress})

    service = GitHubService(client=mock_github_client)
    contents_service = GitHubContentsService(client=mock_contents_client)
    ctx = {
        "update_status": update_status,
        "task_id": "test-123",
        "state": state,
        "repo_url": "https://github.com/owner/repo",
        "github_service": service,
        "contents_service": contents_service,
    }

    repo_result = await fetch_repo(ctx)
    assert repo_result["status"] == "completed"
    state.update(repo_result)

    code_result = await analyze_code(ctx)
    assert code_result["status"] == "completed"
    assert "languages" in code_result["analysis"]

    # Create DB records required by generate_score
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        # Create repo record from pipeline state
        repo_info = state.get("repo_info", {})
        repo_repo = GitHubRepository(session)
        await repo_repo.create(
            task_id="test-123",
            owner=repo_info.get("owner", "owner"),
            name=repo_info.get("name", "repo"),
            full_name=repo_info.get("full_name", "owner/repo"),
            description=repo_info.get("description", ""),
            default_branch=repo_info.get("default_branch", "main"),
            stars=repo_info.get("stars", 0),
            forks=repo_info.get("forks", 0),
            watchers=repo_info.get("watchers", 0),
            open_issues=repo_info.get("open_issues", 0),
            language=repo_info.get("language", "Python"),
        )

        # Create analysis record from pipeline state
        analysis_data = state.get("analysis", {})
        analysis_repo = AnalysisRepository(session)
        await analysis_repo.create(
            task_id="test-123",
            tech_stack=analysis_data.get("tech_stack", {}),
            engineering=analysis_data.get("engineering", {}),
        )

        # Pass session to generate_score
        ctx["session"] = session

        score_result = await generate_score(ctx)
        assert score_result["status"] == "completed"

    report_result = await generate_report(ctx)
    assert report_result["status"] == "completed"

    assert len(updates) >= 4
