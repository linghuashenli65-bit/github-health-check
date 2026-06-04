import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.github.models import Repository
from app.domains.github.repository import GitHubRepository


@pytest.mark.asyncio
async def test_create_repository(db_session: AsyncSession):
    """Given repo data, When create, Then Repository is persisted."""
    repo = GitHubRepository(db_session)
    created = await repo.create(
        task_id="task-123",
        owner="test-owner",
        name="test-repo",
        full_name="test-owner/test-repo",
        description="A test repo",
        default_branch="main",
        license_name="MIT",
        stars=100,
        forks=20,
        watchers=10,
        open_issues=5,
        language="Python",
        repo_created_at="2023-01-01T00:00:00",
        repo_updated_at="2024-06-01T00:00:00",
    )
    assert created.id is not None
    assert created.task_id == "task-123"
    assert created.owner == "test-owner"
    assert created.name == "test-repo"
    assert created.full_name == "test-owner/test-repo"
    assert created.description == "A test repo"
    assert created.default_branch == "main"
    assert created.license_name == "MIT"
    assert created.stars == 100
    assert created.forks == 20
    assert created.watchers == 10
    assert created.open_issues == 5
    assert created.language == "Python"


@pytest.mark.asyncio
async def test_get_repository_by_task_id(db_session: AsyncSession):
    """Given a repository exists, When get_by_task_id, Then returns it."""
    repo_repo = GitHubRepository(db_session)
    created = await repo_repo.create(
        task_id="task-456",
        owner="owner2",
        name="repo2",
        full_name="owner2/repo2",
    )

    result = await repo_repo.get_by_task_id("task-456")
    assert result is not None
    assert result.id == created.id
    assert result.owner == "owner2"
    assert result.name == "repo2"


@pytest.mark.asyncio
async def test_get_repository_by_task_id_not_found(db_session: AsyncSession):
    """Given no repository, When get_by_task_id, Then returns None."""
    repo_repo = GitHubRepository(db_session)
    result = await repo_repo.get_by_task_id("nonexistent")
    assert result is None
