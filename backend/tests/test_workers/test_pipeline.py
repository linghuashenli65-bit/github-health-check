import pytest

from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report


@pytest.mark.asyncio
async def test_fetch_repo_updates_task_status():
    """Given a task context, When fetch_repo runs, Then it returns completed status."""
    updates = {}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates["status"] = status
        updates["progress"] = progress
        updates["current_step"] = current_step

    ctx = {"update_status": update_status, "task_id": "test-123"}
    result = await fetch_repo(ctx)
    assert result["status"] == "completed"
    assert "repo_info" in result


@pytest.mark.asyncio
async def test_full_pipeline_simulated():
    """Given a task ID, When the full pipeline runs sequentially, Then all steps complete."""
    state = {}
    updates = []

    async def update_status(ctx, status, progress, current_step=None, error=None):
        updates.append({"status": status, "progress": progress})

    ctx = {
        "update_status": update_status,
        "task_id": "test-123",
        "state": state,
    }

    repo_result = await fetch_repo(ctx)
    assert repo_result["status"] == "completed"
    state.update(repo_result)

    code_result = await analyze_code(ctx)
    assert code_result["status"] == "completed"

    score_result = await generate_score(ctx)
    assert score_result["status"] == "completed"

    report_result = await generate_report(ctx)
    assert report_result["status"] == "completed"

    assert len(updates) >= 4
