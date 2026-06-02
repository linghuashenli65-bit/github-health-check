import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import TaskStatus
from app.domains.task.repository import TaskRepository
from app.domains.task.service import TaskService


@pytest.fixture
def service(db_session: AsyncSession) -> TaskService:
    repo = TaskRepository(db_session)
    return TaskService(repo)


@pytest.mark.asyncio
async def test_create_task_with_valid_url(service: TaskService):
    """Given a valid GitHub URL, When service.create_task is called, Then a task is created."""
    task = await service.create_task("https://github.com/owner/repo")
    assert task.status == TaskStatus.PENDING
    assert task.repo_url == "https://github.com/owner/repo"


@pytest.mark.asyncio
async def test_create_task_with_invalid_url_raises_error(service: TaskService):
    """Given an invalid URL, When service.create_task is called, Then ValueError is raised."""
    with pytest.raises(ValueError, match="must be a GitHub URL"):
        await service.create_task("https://gitlab.com/owner/repo")


@pytest.mark.asyncio
async def test_retry_task_creates_new_with_previous_id(service: TaskService):
    """Given a failed task, When service.retry_task is called, Then a new task links to original."""
    original = await service.create_task("https://github.com/owner/repo")
    retried = await service.retry_task(original.id)
    assert retried is not None
    assert retried.previous_task_id == original.id
    assert retried.status == TaskStatus.PENDING


@pytest.mark.asyncio
async def test_retry_nonexistent_task_returns_none(service: TaskService):
    """Given a nonexistent task ID, When service.retry_task is called, Then None is returned."""
    result = await service.retry_task("nonexistent")
    assert result is None
