"""Tests for the report API endpoint."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domains.report.models import Report


@pytest.mark.asyncio
async def test_get_report_by_task_id(api_client: AsyncClient, engine):
    """Given a report exists, When GET /api/report/{task_id}, Then 200 with report data."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        report = Report(
            task_id=task_id,
            report_data={
                "repository": {"full_name": "owner/repo", "stars": 100},
                "score": {"overall_score": 85.0, "maturity_level": "advanced"},
                "generated_at": "2026-01-01T00:00:00",
            },
        )
        session.add(report)
        await session.commit()

    response = await api_client.get(f"/api/report/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["task_id"] == task_id
    assert data["report_data"]["repository"]["full_name"] == "owner/repo"
    assert data["report_data"]["score"]["overall_score"] == 85.0


@pytest.mark.asyncio
async def test_get_report_not_found(api_client: AsyncClient):
    """Given no report exists, When GET /api/report/{task_id}, Then 404."""
    response = await api_client.get("/api/report/nonexistent")
    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["code"] == "REPORT_NOT_FOUND"


@pytest.mark.asyncio
async def test_get_report_schema(api_client: AsyncClient, engine):
    """Given report data, When GET /api/report/{task_id}, Then all schema fields present."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        report = Report(
            task_id=task_id,
            report_data={"key": "value", "nested": {"a": 1}},
        )
        session.add(report)
        await session.commit()

    response = await api_client.get(f"/api/report/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "task_id" in data
    assert "report_data" in data
    assert "generated_at" in data
    assert data["report_data"]["key"] == "value"
    assert data["report_data"]["nested"]["a"] == 1


@pytest.mark.asyncio
async def test_download_report_html(api_client: AsyncClient, engine):
    """Given a report exists, When GET /api/report/{task_id}/download, Then 200 with HTML."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        report = Report(
            task_id=task_id,
            report_data={
                "repository": {"full_name": "owner/repo", "stars": 100},
                "score": {"overall_score": 85.0, "maturity_level": "advanced", "dimensions": []},
                "ai_review": {},
            },
        )
        session.add(report)
        await session.commit()

    response = await api_client.get(f"/api/report/{task_id}/download")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/html; charset=utf-8"
    assert "attachment" in response.headers["content-disposition"]
    assert response.headers["content-disposition"].startswith("attachment; filename=github-health-report-")
    assert "<!DOCTYPE html>" in response.text
    assert "owner/repo" in response.text
    assert "85" in response.text


@pytest.mark.asyncio
async def test_download_report_not_found(api_client: AsyncClient):
    """Given no report, When GET /api/report/{task_id}/download, Then 404."""
    response = await api_client.get("/api/report/nonexistent/download")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_download_report_pdf(api_client: AsyncClient, engine):
    """Given a report exists, When GET /api/report/{task_id}/pdf, Then 200 with PDF."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        report = Report(
            task_id=task_id,
            report_data={
                "repository": {"full_name": "owner/repo", "stars": 100},
                "score": {"overall_score": 85.0, "maturity_level": "advanced", "dimensions": []},
                "ai_review": {},
            },
        )
        session.add(report)
        await session.commit()

    response = await api_client.get(f"/api/report/{task_id}/pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment" in response.headers["content-disposition"]
    assert response.headers["content-disposition"].startswith("attachment; filename=github-health-report-")
    # PDF files start with %PDF magic bytes
    assert response.content[:5] == b"%PDF-"


@pytest.mark.asyncio
async def test_download_report_pdf_not_found(api_client: AsyncClient):
    """Given no report, When GET /api/report/{task_id}/pdf, Then 404."""
    response = await api_client.get("/api/report/nonexistent/pdf")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_download_report_pdf_empty_data(api_client: AsyncClient, engine):
    """Given report with minimal data, When GET /api/report/{task_id}/pdf, Then 200 with PDF."""
    create_resp = await api_client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        report = Report(
            task_id=task_id,
            report_data={},
        )
        session.add(report)
        await session.commit()

    response = await api_client.get(f"/api/report/{task_id}/pdf")
    assert response.status_code == 200
    assert response.content[:5] == b"%PDF-"
