import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_task_with_valid_url(api_client: AsyncClient):
    """Given a valid GitHub URL, When POST /api/tasks, Then 201 with PENDING task."""
    response = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["repo_url"] == "https://github.com/owner/repo"
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_task_with_invalid_url(api_client: AsyncClient):
    """Given a non-GitHub URL, When POST /api/tasks, Then 422 error."""
    response = await api_client.post("/api/tasks", json={
        "repo_url": "https://gitlab.com/owner/repo"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_task_returns_task(api_client: AsyncClient):
    """Given a task exists, When GET /api/tasks/{id}, Then 200 with task."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    response = await api_client.get(f"/api/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_get_task_not_found(api_client: AsyncClient):
    """Given no task, When GET /api/tasks/nonexistent, Then 404."""
    response = await api_client.get("/api/tasks/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_tasks_returns_paginated(api_client: AsyncClient):
    """Given multiple tasks, When GET /api/tasks, Then paginated list."""
    for i in range(3):
        await api_client.post("/api/tasks", json={
            "repo_url": f"https://github.com/owner/repo{i}"
        })

    response = await api_client.get("/api/tasks?page=1&per_page=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_retry_task_creates_new_task(api_client: AsyncClient):
    """Given a failed task, When POST /api/tasks/{id}/retry, Then 201 with new task linked."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    retry_resp = await api_client.post(f"/api/tasks/{task_id}/retry")
    assert retry_resp.status_code == 201
    assert retry_resp.json()["previous_task_id"] == task_id
