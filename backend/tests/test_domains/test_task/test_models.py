import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import Task, TaskStatus


@pytest.mark.asyncio
async def test_create_task_with_defaults(db_session: AsyncSession):
    """Given a new task, When created with default values, Then status is PENDING and progress is 0."""
    task = Task(repo_url="https://github.com/owner/repo")
    db_session.add(task)
    await db_session.commit()

    result = await db_session.execute(select(Task).where(Task.id == task.id))
    saved = result.scalar_one()
    assert saved.status == TaskStatus.PENDING
    assert saved.progress == 0
    assert saved.repo_url == "https://github.com/owner/repo"
