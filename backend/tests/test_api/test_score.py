"""Tests for the score API endpoint."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.scoring.models import ScoreResult


@pytest.mark.asyncio
async def test_get_score_by_task_id(api_client: AsyncClient, engine):
    """Given a score exists, When GET /api/score/{task_id}, Then 200 with score data."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        score = ScoreResult(
            task_id=task_id,
            overall_score=78.5,
            maturity_level="maturing",
            dimensions=[
                {"name": "community_activity", "score": 80, "weight": 0.15, "weighted_score": 12.0, "details": {"stars": 1000}},
                {"name": "code_quality", "score": 75, "weight": 0.25, "weighted_score": 18.75, "details": None},
            ],
        )
        session.add(score)
        await session.commit()

    response = await api_client.get(f"/api/score/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert data["overall_score"] == 78.5
    assert data["maturity_level"] == "maturing"
    assert len(data["dimensions"]) == 2
    assert data["dimensions"][0]["name"] == "community_activity"


@pytest.mark.asyncio
async def test_get_score_not_found(api_client: AsyncClient):
    """Given no score exists, When GET /api/score/{task_id}, Then 404."""
    response = await api_client.get("/api/score/nonexistent")
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["code"] == "SCORE_NOT_FOUND"


@pytest.mark.asyncio
async def test_get_score_schema(api_client: AsyncClient, engine):
    """Given score data, When GET /api/score/{task_id}, Then all schema fields present."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        score = ScoreResult(
            task_id=task_id,
            overall_score=92.0,
            maturity_level="excellent",
            dimensions=[
                {"name": "community_activity", "score": 90, "weight": 0.15, "weighted_score": 13.5, "details": {"stars": 10000}},
                {"name": "tech_stack", "score": 85, "weight": 0.10, "weighted_score": 8.5, "details": None},
                {"name": "engineering_standards", "score": 95, "weight": 0.20, "weighted_score": 19.0, "details": None},
                {"name": "code_quality", "score": 90, "weight": 0.25, "weighted_score": 22.5, "details": None},
                {"name": "security", "score": 95, "weight": 0.20, "weighted_score": 19.0, "details": None},
                {"name": "ai_readiness", "score": 85, "weight": 0.10, "weighted_score": 8.5, "details": None},
            ],
        )
        session.add(score)
        await session.commit()

    response = await api_client.get(f"/api/score/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "task_id" in data
    assert "overall_score" in data
    assert "maturity_level" in data
    assert "dimensions" in data
    assert "scored_at" in data
    assert data["overall_score"] == 92.0
    assert data["maturity_level"] == "excellent"
    for dim in data["dimensions"]:
        assert "name" in dim
        assert "score" in dim
        assert "weight" in dim
        assert "weighted_score" in dim


@pytest.mark.asyncio
async def test_get_score_no_dimensions(api_client: AsyncClient, engine):
    """Given a score with empty dimensions, When GET /api/score/{task_id}, Then returns empty list."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        score = ScoreResult(
            task_id=task_id,
            overall_score=0,
            maturity_level="initial",
            dimensions=[],
        )
        session.add(score)
        await session.commit()

    response = await api_client.get(f"/api/score/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["dimensions"] == []
    assert data["overall_score"] == 0
