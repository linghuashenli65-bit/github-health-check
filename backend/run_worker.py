"""Entry point to run the worker.

Usage:
    python run_worker.py              # ARQ worker
    python run_worker.py --polling    # Fallback polling worker
"""
import importlib
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)

if __name__ == "__main__":
    if "--polling" in sys.argv:
        import asyncio

        # Force-reload key modules that may have been edited since the worker
        # was last started.  This prevents stale bytecode from surviving
        # across restarts.

        importlib.invalidate_caches()

        _KEY_MODULES = [
            "app.core.database",
            "app.core.config",
            "app.core.exceptions",
            "app.domains.github.service",
            "app.domains.github.contents_service",
            "app.domains.github.repository",
            "app.domains.github.models",
            "app.domains.analysis.repository",
            "app.domains.scoring.repository",
            "app.domains.report.repository",
            "app.domains.ai_review.repository",
            "app.domains.task.repository",
            "app.workers.tasks.fetch_repo",
            "app.workers.tasks.analyze_code",
            "app.workers.tasks.generate_score",
            "app.workers.tasks.generate_report",
        ]
        for mod_name in _KEY_MODULES:
            try:
                mod = sys.modules.get(mod_name)
                if mod is not None:
                    importlib.reload(mod)
            except Exception:
                pass  # not yet imported — fine

        from app.workers.worker import run_worker_loop
        from app.core.config import settings

        logger = logging.getLogger("worker")
        logger.info("Starting polling worker (checking every 2s for PENDING tasks)...")
        token_status = "已配置 ({}...)".format(settings.github_token[:12]) if settings.github_token else "未配置"
        logger.info("GitHub Token: %s", token_status)
        asyncio.run(run_worker_loop())
    else:
        from app.workers.arq_settings import WorkerSettings
        from arq import run_worker
        run_worker(WorkerSettings)
