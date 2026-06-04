import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.analysis.models import AnalysisResult


@pytest.mark.asyncio
async def test_get_analysis_by_task_id(api_client: AsyncClient, engine):
    """Given an analysis exists, When GET /api/analysis/{task_id}, Then 200."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        result = AnalysisResult(
            id=str(uuid.uuid4()),
            task_id=task_id,
            tech_stack={"languages": {"Python": 100}, "frameworks": ["FastAPI"]},
            engineering={"test_framework": "pytest", "has_readme": True},
            code_quality={"overall_score": 75, "file_sizes": {"total_files": 10}},
            security={"overall_score": 90, "secrets_count": 0, "has_security_issues": False},
            ai_analysis={"has_ai_components": False, "ai_readiness_score": 0, "capabilities": []},
        )
        session.add(result)
        await session.commit()

    response = await api_client.get(f"/api/analysis/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert data["tech_stack"]["languages"]["Python"] == 100
    assert data["engineering"]["test_framework"] == "pytest"
    assert data["code_quality"]["overall_score"] == 75
    assert data["security"]["overall_score"] == 90
    assert data["ai_analysis"] is not None
    assert data["ai_analysis"]["has_ai_components"] is False


@pytest.mark.asyncio
async def test_get_analysis_not_found(api_client: AsyncClient):
    """Given no analysis, When GET /api/analysis/{task_id}, Then 404."""
    response = await api_client.get("/api/analysis/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_analysis_schema(api_client: AsyncClient, engine):
    """Given analysis data, When GET /api/analysis/{task_id}, Then schema is correct."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        result = AnalysisResult(
            id=str(uuid.uuid4()),
            task_id=task_id,
            tech_stack={
                "languages": {"TypeScript": 60, "JavaScript": 40},
                "frameworks": ["React", "Next.js"],
                "build_tools": ["vite", "npm scripts"],
                "package_managers": ["npm"],
                "dependencies": {"dependencies": ["react@^18"]},
            },
            engineering={
                "test_framework": "jest",
                "has_readme": True,
                "has_contributing": False,
                "ci_cd": ["GitHub Actions"],
                "code_style": ["eslint", "prettier"],
                "has_dockerfile": True,
            },
            code_quality={"overall_score": 85, "file_sizes": {"total_files": 20}, "technical_debt": {"total_count": 3}},
            security={"overall_score": 95, "secrets_count": 0, "has_security_issues": False},
            ai_analysis={"has_ai_components": True, "ai_readiness_score": 45, "capabilities": ["LLM Integration"]},
        )
        session.add(result)
        await session.commit()

    response = await api_client.get(f"/api/analysis/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "task_id" in data
    assert "tech_stack" in data
    assert "engineering" in data
    assert "code_quality" in data
    assert "security" in data
    assert "ai_analysis" in data
    assert "analyzed_at" in data

    ts = data["tech_stack"]
    assert "languages" in ts
    assert "frameworks" in ts
    assert "build_tools" in ts
    assert "package_managers" in ts

    eng = data["engineering"]
    assert "test_framework" in eng
    assert "has_readme" in eng
    assert "ci_cd" in eng
    assert "code_style" in eng

    cq = data["code_quality"]
    assert cq is not None
    assert "overall_score" in cq
    assert cq["overall_score"] == 85
    assert "file_sizes" in cq
    assert "technical_debt" in cq

    sec = data["security"]
    assert sec is not None
    assert "overall_score" in sec
    assert sec["overall_score"] == 95
    assert "secrets_count" in sec
    assert "has_security_issues" in sec

    ai = data["ai_analysis"]
    assert ai is not None
    assert "has_ai_components" in ai
    assert ai["has_ai_components"] is True
    assert "ai_readiness_score" in ai
    assert ai["ai_readiness_score"] == 45
    assert "capabilities" in ai
