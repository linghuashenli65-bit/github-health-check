"""Helper to enqueue tasks to ARQ from the API layer."""
from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import settings

_pool = None


async def _get_pool():
    global _pool
    if _pool is None:
        _pool = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    return _pool


async def enqueue_task(task_id: str, repo_url: str) -> bool:
    """Enqueue a task to ARQ for async processing."""
    try:
        redis = await _get_pool()
        job = await redis.enqueue_job(
            "run_arq_pipeline",
            task_id=task_id,
            repo_url=repo_url,
        )
        return job is not None
    except Exception:
        return False
