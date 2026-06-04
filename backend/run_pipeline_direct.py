"""Run a full pipeline directly.

Usage:
    python run_pipeline_direct.py <github-url>       # Create task + run
    python run_pipeline_direct.py --task-id <id>     # Run existing task
"""
import asyncio
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)

from app.workers.worker import run_pipeline


async def main():
    from app.core.database import async_session_factory
    from app.domains.task.models import Task
    from sqlalchemy import select

    if len(sys.argv) >= 3 and sys.argv[1] == "--task-id":
        task_id = sys.argv[2]
        # Verify task exists
        async with async_session_factory() as session:
            result = await session.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one_or_none()
            if task is None:
                print(f"Task not found: {task_id}")
                return
            print(f"Running pipeline for existing task: {task_id} ({task.repo_url})")
    else:
        repo_url = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/pallets/flask"
        async with async_session_factory() as session:
            task = Task(repo_url=repo_url)
            session.add(task)
            await session.commit()
            task_id = task.id
            print(f"Created task: {task_id} for {repo_url}")

    # Run full pipeline
    await run_pipeline(task_id)

    # Show result
    async with async_session_factory() as session:
        result = await session.execute(select(Task).where(Task.id == task_id))
        task = result.scalar_one()
        print(f"Final status: {task.status}")
        print(f"Progress: {task.progress}%")
        if task.error_message:
            print(f"Error: {task.error_message}")

asyncio.run(main())
