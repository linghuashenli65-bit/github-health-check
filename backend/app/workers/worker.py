import asyncio
import logging
import os
import sys
from typing import Any

from sqlalchemy import select

from app.core.database import async_session_factory
from app.core.exceptions import AppError
from app.domains.task.models import Task, TaskStatus
from app.domains.task.repository import TaskRepository
from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report

logger = logging.getLogger(__name__)

PIPELINE = [
    ("fetching", fetch_repo),
    ("analyzing", analyze_code),
    ("scoring", generate_score),
    ("reporting", generate_report),
]


async def run_pipeline(task_id: str):
    state: dict[str, Any] = {}
    context = {"task_id": task_id, "state": state}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        context["current_status"] = status
        context["current_progress"] = progress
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

    # Load task info to provide to pipeline steps
    async with async_session_factory() as session:
        result = await session.execute(
            select(Task).where(Task.id == task_id)
        )
        task = result.scalar_one_or_none()
        if task:
            context["repo_url"] = task.repo_url

    try:
        await update_status(context, "fetching", 5, "正在初始化分析...")

        for status_name, task_func in PIPELINE:
            # Provide a session for pipeline steps that need DB access
            async with async_session_factory() as pipeline_session:
                context["session"] = pipeline_session
                context["current_status"] = status_name
                result = await task_func(context)
                state.update(result)

        await update_status(context, "completed", 100, "分析完成")
    except AppError as e:
        logger.error(
            "Pipeline failed for task %s: [%s] %s", task_id, e.code, e.message
        )
        async with async_session_factory() as session:
            repo = TaskRepository(session)
            await repo.update_status(
                task_id=task_id,
                status="failed",
                progress=context.get("current_progress", 0),
                error_message=f"[{e.code}] {e.message}",
            )
    except Exception as e:
        logger.exception("Pipeline failed for task %s: %s", task_id, e)
        async with async_session_factory() as session:
            repo = TaskRepository(session)
            await repo.update_status(
                task_id=task_id,
                status="failed",
                progress=context.get("current_progress", 0),
                error_message=str(e),
            )


async def _monitor_subprocess(proc: asyncio.subprocess.Process, task_id: str):
    """Wait for a pipeline subprocess to finish and log the result."""
    try:
        stdout, stderr = await proc.communicate()
        if proc.returncode == 0:
            logger.info("Pipeline subprocess for task %s completed successfully", task_id)
        else:
            logger.error(
                "Pipeline subprocess for task %s failed (rc=%d): %s",
                task_id, proc.returncode, stderr.decode(errors="replace")[-800:],
            )
    except Exception as e:
        logger.warning("Error monitoring subprocess for task %s: %s", task_id, e)


async def run_worker_loop():
    # Resolve the standalone runner script relative to this file
    _this_file = os.path.abspath(__file__)
    _backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(_this_file)))
    _runner = os.path.join(_backend_dir, "run_pipeline_direct.py")

    logger.info("Worker loop started — polling every 2s for PENDING tasks")
    logger.info("Pipeline runner: %s %s --task-id <id>", sys.executable, _runner)

    while True:
        try:
            async with async_session_factory() as session:
                result = await session.execute(
                    select(Task).where(Task.status == TaskStatus.PENDING).limit(1)
                )
                task = result.scalar_one_or_none()
                if task:
                    logger.info("Found PENDING task: %s (repo: %s)", task.id, task.repo_url)
                    proc = await asyncio.create_subprocess_exec(
                        sys.executable, _runner, "--task-id", task.id,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                    asyncio.create_task(_monitor_subprocess(proc, task.id))
        except Exception as e:
            logger.warning("Worker loop error: %s", e)
        await asyncio.sleep(2)
