"""ARQ worker pool settings.

Run with: arq app.workers.arq_settings.WorkerSettings
"""
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings as app_settings
from app.core.database import async_session_factory
from app.domains.task.repository import TaskRepository
from app.workers.worker import run_pipeline


async def startup(ctx):
    """Create a DB session for the job context."""
    ctx["session_factory"] = async_session_factory


async def shutdown(ctx):
    """Cleanup on worker shutdown."""
    pass


async def update_task_status(ctx, task_id: str, status: str, progress: int,
                             current_step: str | None = None, error: str | None = None):
    """Update task status in the database."""
    async with async_session_factory() as session:
        repo = TaskRepository(session)
        await repo.update_status(
            task_id=task_id,
            status=status,
            progress=progress,
            current_step=current_step,
            error_message=error,
        )


async def run_arq_pipeline(ctx, task_id: str, repo_url: str | None = None):
    """ARQ job wrapper around the existing pipeline runner."""
    context = {"task_id": task_id, "state": {}, "repo_url": repo_url}

    async def update_status(status, progress, current_step=None, error=None):
        async with async_session_factory() as session:
            repo = TaskRepository(session)
            await repo.update_status(
                task_id=task_id,
                status=status,
                progress=progress,
                current_step=current_step,
                error_message=error,
            )

    context["update_status"] = update_status
    await run_pipeline(context)



class WorkerSettings:
    functions = [run_arq_pipeline]
    redis_settings = app_settings.redis_url
    on_startup = startup
    on_shutdown = shutdown
    job_timeout = 600  # 10 minutes max per job
    max_tasks = 10  # process up to 10 jobs concurrently
