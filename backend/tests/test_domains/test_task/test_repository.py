import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import Task, TaskStatus
from app.domains.task.repository import TaskRepository
from app.domains.task.schemas import TaskCreateRequest


@pytest.mark.asyncio
async def test_create_task_saves_to_database(db_session: AsyncSession):
    """Given a valid create request, When repository.create is called, Then a Task is persisted with PENDING status."""
    repo = TaskRepository(db_session)
    request = TaskCreateRequest(repo_url="https://github.com/test/repo")
    task = await repo.create(request)
    assert task.repo_url == "https://github.com/test/repo"
    assert task.status == TaskStatus.PENDING
    assert task.progress == 0


@pytest.mark.asyncio
async def test_get_task_by_id_returns_task(db_session: AsyncSession):
    """Given a task exists, When repository.get_by_id is called, Then the task is returned."""
    repo = TaskRepository(db_session)
    request = TaskCreateRequest(repo_url="https://github.com/test/repo")
    created = await repo.create(request)
    found = await repo.get_by_id(created.id)
    assert found is not None
    assert found.id == created.id


@pytest.mark.asyncio
async def test_get_task_by_id_returns_none_for_missing(db_session: AsyncSession):
    """Given no task exists, When repository.get_by_id is called, Then None is returned."""
    repo = TaskRepository(db_session)
    found = await repo.get_by_id("nonexistent")
    assert found is None


@pytest.mark.asyncio
async def test_list_tasks_returns_paginated_results(db_session: AsyncSession):
    """Given multiple tasks exist, When repository.list is called, Then paginated results are returned."""
    repo = TaskRepository(db_session)
    for i in range(5):
        request = TaskCreateRequest(repo_url=f"https://github.com/test/repo{i}")
        await repo.create(request)

    items, total = await repo.list(page=1, per_page=2)
    assert total == 5
    assert len(items) == 2


@pytest.mark.asyncio
async def test_update_status_changes_task_status(db_session: AsyncSession):
    """Given a task, When update_status is called, Then task status and progress are updated."""
    repo = TaskRepository(db_session)
    request = TaskCreateRequest(repo_url="https://github.com/test/repo")
    task = await repo.create(request)

    updated = await repo.update_status(
        task_id=task.id,
        status="fetching",
        progress=25,
        current_step="Fetching repository",
    )
    assert updated is not None
    assert updated.status == TaskStatus.FETCHING
    assert updated.progress == 25
    assert updated.current_step == "Fetching repository"
