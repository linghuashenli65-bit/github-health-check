import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.analysis.models import AnalysisResult


@pytest.mark.asyncio
async def test_create_analysis_result(db_session: AsyncSession):
    """Given analysis data, When creating AnalysisResult, Then it's persisted."""
    result = AnalysisResult(
        task_id="task-1",
        tech_stack={
            "languages": {"Python": 80, "JavaScript": 20},
            "frameworks": ["FastAPI", "React"],
            "build_tools": ["npm", "vite"],
            "package_managers": ["pip", "npm"],
        },
        engineering={
            "test_framework": "pytest",
            "has_readme": True,
            "has_ci_cd": True,
            "ci_cd_tools": ["GitHub Actions"],
        },
    )
    db_session.add(result)
    await db_session.commit()

    saved = await db_session.execute(
        select(AnalysisResult).where(AnalysisResult.task_id == "task-1")
    )
    saved_result = saved.scalar_one()
    assert saved_result.task_id == "task-1"
    assert saved_result.tech_stack["languages"]["Python"] == 80
    assert saved_result.engineering["test_framework"] == "pytest"
    assert saved_result.analyzed_at is not None
