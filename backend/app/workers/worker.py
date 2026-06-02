import asyncio
from typing import Any

from sqlalchemy import select

from app.core.database import async_session_factory
from app.domains.task.models import Task, TaskStatus
from app.domains.task.repository import TaskRepository
from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report

PIPELINE = [
    ("fetching", fetch_repo),
    ("analyzing", analyze_code),
    ("scoring", generate_score),
    ("reporting", generate_report),
]


async def update_task_status(
    session: AsyncSession, task_id: str, status: str, progress: int,
    current_step: str | None = None, error: str | None = None,
):
    from sqlalchemy.ext.asyncio import AsyncSession  # noqa: F811
    repo = TaskRepository(session)
    await repo.update_status(
        task_id=task_id,
        status=status,
        progress=progress,
        current_step=current_step,
        error_message=error,
    )


async def run_pipeline(task_id: str):
    state: dict[str, Any] = {}
    context = {"task_id": task_id, "state": state}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        context["current_status"] = status
        context["current_progress"] = progress
        async with async_session_factory() as session:
            await update_task_status(
                session, task_id, status, progress, current_step, error,
            )

    context["update_status"] = update_status

    try:
        await update_status(context, "fetching", 5, "正在初始化分析...")

        for status_name, task_func in PIPELINE:
            context["current_status"] = status_name
            result = await task_func(context)
            state.update(result)

        await update_status(context, "completed", 100, "分析完成")
    except Exception as e:
        async with async_session_factory() as session:
            await update_task_status(
                session, task_id, "failed",
                context.get("current_progress", 0),
                error=str(e),
            )


async def run_worker_loop():
    while True:
        try:
            async with async_session_factory() as session:
                result = await session.execute(
                    select(Task).where(Task.status == TaskStatus.PENDING).limit(1)
                )
                task = result.scalar_one_or_none()
                if task:
                    asyncio.create_task(run_pipeline(task.id))
        except Exception:
            pass
        await asyncio.sleep(2)
