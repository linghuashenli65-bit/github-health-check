import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.analysis.repository import AnalysisRepository


@pytest.mark.asyncio
async def test_create_analysis(db_session: AsyncSession):
    """Given analysis data, When create, Then AnalysisResult is saved."""
    repo = AnalysisRepository(db_session)
    result = await repo.create(
        task_id="task-analysis-1",
        tech_stack={"languages": {"Python": 100}, "frameworks": ["FastAPI"]},
        engineering={"test_framework": "pytest", "has_readme": True},
        code_quality={"overall_score": 75},
        security={"overall_score": 90, "has_security_issues": False},
    )
    assert result.id is not None
    assert result.task_id == "task-analysis-1"
    assert result.tech_stack["frameworks"] == ["FastAPI"]
    assert result.engineering["test_framework"] == "pytest"
    assert result.code_quality is not None
    assert result.code_quality["overall_score"] == 75
    assert result.security is not None
    assert result.security["overall_score"] == 90
    assert result.ai_analysis is None  # not passed


@pytest.mark.asyncio
async def test_get_analysis_by_task_id(db_session: AsyncSession):
    """Given analysis exists, When get_by_task_id, Then returns it."""
    repo = AnalysisRepository(db_session)
    await repo.create(task_id="task-abc", tech_stack={"languages": {"Go": 100}})

    result = await repo.get_by_task_id("task-abc")
    assert result is not None
    assert result.tech_stack["languages"]["Go"] == 100


@pytest.mark.asyncio
async def test_get_analysis_not_found(db_session: AsyncSession):
    """Given no analysis, When get_by_task_id, Then returns None."""
    repo = AnalysisRepository(db_session)
    result = await repo.get_by_task_id("nonexistent")
    assert result is None
