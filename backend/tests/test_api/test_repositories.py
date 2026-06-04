import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.github.models import Repository


@pytest.mark.asyncio
async def test_get_repository_by_task_id(api_client: AsyncClient, engine):
    """Given a completed task with repository data, When GET /api/repositories/{task_id},
    Then 200 with repository info."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        repo = Repository(
            id=str(uuid.uuid4()),
            task_id=task_id,
            owner="owner",
            name="repo",
            full_name="owner/repo",
        )
        session.add(repo)
        await session.commit()

    response = await api_client.get(f"/api/repositories/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert data["owner"] == "owner"
    assert data["name"] == "repo"
    assert data["full_name"] == "owner/repo"


@pytest.mark.asyncio
async def test_get_repository_not_found(api_client: AsyncClient):
    """Given no repository for task, When GET /api/repositories/{task_id},
    Then 404."""
    response = await api_client.get("/api/repositories/nonexistent-task")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_repository_schema(api_client: AsyncClient, engine):
    """Given a task with repository, When GET /api/repositories/{task_id},
    Then all fields match RepositoryResponse schema."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        repo = Repository(
            id=str(uuid.uuid4()),
            task_id=task_id,
            owner="owner",
            name="repo",
            full_name="owner/repo",
            description="Test repository",
            default_branch="main",
            license_name="MIT",
            stars=100,
            forks=20,
            watchers=10,
            open_issues=5,
            language="Python",
        )
        session.add(repo)
        await session.commit()

    response = await api_client.get(f"/api/repositories/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] is not None
    assert data["task_id"] == task_id
    assert data["owner"] == "owner"
    assert data["name"] == "repo"
    assert data["full_name"] == "owner/repo"
    assert data["description"] == "Test repository"
    assert data["default_branch"] == "main"
    assert data["license_name"] == "MIT"
    assert data["stars"] == 100
    assert data["forks"] == 20
    assert data["watchers"] == 10
    assert data["open_issues"] == 5
    assert data["language"] == "Python"
    assert data["fetched_at"] is not None
