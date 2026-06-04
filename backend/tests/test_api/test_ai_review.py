"""Tests for the AI review API endpoint."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.ai_review.models import AIReview


@pytest.mark.asyncio
async def test_get_ai_review_by_task_id(api_client: AsyncClient, engine):
    """Given an AI review exists, When GET /api/ai-review/{task_id}, Then 200."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        review = AIReview(
            task_id=task_id,
            interview_questions={
                "questions": [
                    {"category": "tech_stack", "question": "Test question?", "difficulty": "medium",
                     "relevance": "tech_stack", "source": "ai_generated"},
                ]
            },
            recruitment_evaluation={
                "overall_recommendation": "强烈推荐",
                "technical_summary": "项目技术栈扎实",
                "role_fit": ["适合后端团队"],
                "strengths": ["技术栈现代化"],
                "concerns": ["未发现明显问题"],
                "skill_scores": [
                    {"skill": "Python", "score": 80, "description": "主要使用 Python"},
                ],
                "recommended_roles": ["后端工程师", "全栈工程师"],
            },
        )
        session.add(review)
        await session.commit()

    response = await api_client.get(f"/api/ai-review/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert len(data["interview_questions"]) == 1
    assert data["interview_questions"][0]["question"] == "Test question?"
    assert data["recruitment_evaluation"] is not None
    assert data["recruitment_evaluation"]["overall_recommendation"] == "强烈推荐"
    assert len(data["recruitment_evaluation"]["skill_scores"]) == 1


@pytest.mark.asyncio
async def test_get_ai_review_not_found(api_client: AsyncClient):
    """Given no AI review, When GET /api/ai-review/{task_id}, Then 404."""
    response = await api_client.get("/api/ai-review/nonexistent")
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["code"] == "AI_REVIEW_NOT_FOUND"


@pytest.mark.asyncio
async def test_get_ai_review_schema(api_client: AsyncClient, engine):
    """Given AI review data, When GET /api/ai-review/{task_id}, Then schema is correct."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        review = AIReview(
            task_id=task_id,
            interview_questions={
                "questions": [
                    {"category": "tech_stack", "question": "Q1?", "difficulty": "easy", "relevance": "tech_stack", "source": "ai_generated"},
                    {"category": "engineering", "question": "Q2?", "difficulty": "hard", "relevance": "engineering", "source": "ai_generated"},
                ]
            },
            recruitment_evaluation={
                "overall_recommendation": "推荐",
                "technical_summary": "Summary text",
                "role_fit": ["fit1", "fit2"],
                "strengths": ["strength1"],
                "concerns": ["concern1"],
                "skill_scores": [
                    {"skill": "Python", "score": 85, "description": "desc"},
                    {"skill": "工程实践", "score": 70, "description": "desc2"},
                ],
                "recommended_roles": ["role1", "role2"],
            },
        )
        session.add(review)
        await session.commit()

    response = await api_client.get(f"/api/ai-review/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "task_id" in data
    assert "interview_questions" in data
    assert "recruitment_evaluation" in data
    assert "reviewed_at" in data

    assert len(data["interview_questions"]) == 2
    for q in data["interview_questions"]:
        assert "category" in q
        assert "question" in q
        assert "difficulty" in q
        assert "relevance" in q

    rec = data["recruitment_evaluation"]
    assert rec["overall_recommendation"] == "推荐"
    assert rec["technical_summary"] == "Summary text"
    assert len(rec["role_fit"]) == 2
    assert len(rec["strengths"]) == 1
    assert len(rec["concerns"]) == 1
    assert len(rec["skill_scores"]) == 2
    assert len(rec["recommended_roles"]) == 2


@pytest.mark.asyncio
async def test_get_ai_review_no_recruitment_evaluation(api_client: AsyncClient, engine):
    """Given AI review without recruitment evaluation, When GET, Then returns None for evaluation."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        review = AIReview(
            task_id=task_id,
            interview_questions={"questions": []},
            recruitment_evaluation={},
        )
        session.add(review)
        await session.commit()

    response = await api_client.get(f"/api/ai-review/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["recruitment_evaluation"] is None
    assert data["interview_questions"] == []


@pytest.mark.asyncio
async def test_get_ai_review_empty_questions(api_client: AsyncClient, engine):
    """Given AI review with empty questions dict, When GET, Then returns empty list."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        review = AIReview(
            task_id=task_id,
            interview_questions={},
            recruitment_evaluation={},
        )
        session.add(review)
        await session.commit()

    response = await api_client.get(f"/api/ai-review/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["interview_questions"] == []
