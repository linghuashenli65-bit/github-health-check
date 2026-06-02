from typing import Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import Task
from app.domains.task.schemas import TaskCreateRequest


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, request: TaskCreateRequest) -> Task:
        task = Task(repo_url=request.repo_url)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get_by_id(self, task_id: str) -> Task | None:
        result = await self.session.execute(
            select(Task).where(Task.id == task_id)
        )
        return result.scalar_one_or_none()

    async def list(
        self, page: int = 1, per_page: int = 20
    ) -> Tuple[list[Task], int]:
        count_result = await self.session.execute(select(func.count(Task.id)))
        total = count_result.scalar() or 0

        result = await self.session.execute(
            select(Task)
            .order_by(Task.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        items = list(result.scalars().all())
        return items, total

    async def update_status(
        self,
        task_id: str,
        status: str,
        progress: int | None = None,
        current_step: str | None = None,
        error_message: str | None = None,
    ) -> Task | None:
        task = await self.get_by_id(task_id)
        if task is None:
            return None
        task.status = status
        if progress is not None:
            task.progress = progress
        if current_step is not None:
            task.current_step = current_step
        if error_message is not None:
            task.error_message = error_message
        await self.session.commit()
        await self.session.refresh(task)
        return task
