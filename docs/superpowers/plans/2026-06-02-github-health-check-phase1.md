# Phase 1: 仓库导入与分析任务管理 — 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the GitHub repository import, task management, and history tracking system (Epic 1 + Epic 13).

**Architecture:** FastAPI + PostgreSQL + Redis + ARQ for async task pipeline. React + Vite + TanStack Query for frontend. Domain-driven backend structure with task/github/analysis/scoring/ai_review/report domains. Phase 1 implements task and github domains; analysis/scoring domains get stub workers.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Alembic, ARQ, pytest, React 18, TypeScript, Vite, TanStack Query, Tailwind CSS

---

### Task 1: Project Scaffold & Core Infrastructure

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/requirements.txt`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/core/__init__.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/core/database.py`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_api/__init__.py`
- Create: `backend/tests/test_api/test_health.py`

- [ ] **Step 1: Write the failing health check test**

```python
# backend/tests/conftest.py
import asyncio
from typing import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
```

```python
# backend/tests/test_api/test_health.py
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check_returns_ok(client: AsyncClient):
    """Given the app is running, When a GET /health request is made, Then it returns 200 with status ok."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
pip install -r requirements.txt 2>/dev/null || true
python -m pytest tests/test_api/test_health.py -v
```
Expected: FAIL — `ModuleNotFoundError: No module named 'app'` (app doesn't exist yet)

- [ ] **Step 3: Write minimal project files**

```python
# backend/pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "N", "W"]
```

```
# backend/requirements.txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy[asyncio]==2.0.35
asyncpg==0.30.0
alembic==1.13.0
redis==5.1.0
arq==0.26.0
pydantic==2.9.0
pydantic-settings==2.5.0
httpx==0.27.0
pytest==8.3.0
pytest-asyncio==0.24.0
```

```python
# backend/app/__init__.py
```

```python
# backend/app/core/__init__.py
```

```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/gh_health"
    redis_url: str = "redis://localhost:6379/0"
    github_token: str | None = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
```

```python
# backend/app/core/database.py
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_session() -> AsyncSession:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
```

```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="GitHub Health Check", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
pip install -r requirements.txt -q
python -m pytest tests/test_api/test_health.py -v
```
Expected: PASS — `test_health_check_returns_ok PASSED`

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git init
git add -A
git commit -m "feat: scaffold FastAPI project with health check endpoint"
```

---

### Task 2: Task Domain — Model & Schemas

**Files:**
- Create: `backend/app/domains/__init__.py`
- Create: `backend/app/domains/task/__init__.py`
- Create: `backend/app/domains/task/models.py`
- Create: `backend/app/domains/task/schemas.py`

- [ ] **Step 1: Write the failing model test**

```python
# backend/tests/test_domains/__init__.py
```

```python
# backend/tests/test_domains/test_task/__init__.py
```

```python
# backend/tests/test_domains/test_task/test_models.py
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import Task, TaskStatus


@pytest.mark.asyncio
async def test_create_task_with_defaults(db_session: AsyncSession):
    """Given a new task, When created with default values, Then status is PENDING and progress is 0."""
    task = Task(repo_url="https://github.com/owner/repo")
    db_session.add(task)
    await db_session.commit()

    result = await db_session.execute(select(Task).where(Task.id == task.id))
    saved = result.scalar_one()
    assert saved.status == TaskStatus.PENDING
    assert saved.progress == 0
    assert saved.repo_url == "https://github.com/owner/repo"
```

Update conftest.py to add db_session fixture:

```python
# backend/tests/conftest.py (modify)
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base
from app.main import app

# Use SQLite for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

@pytest_asyncio.fixture(scope="session")
async def engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
```

- [ ] **Step 2: Run model test to verify it fails**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
pip install aiosqlite -q
python -m pytest tests/test_domains/test_task/test_models.py -v
```
Expected: FAIL — `ModuleNotFoundError: No module named 'app.domains'` or `ImportError: cannot import name 'Task'`

- [ ] **Step 3: Write Task model & schemas**

```python
# backend/app/domains/__init__.py
```

```python
# backend/app/domains/task/__init__.py
```

```python
# backend/app/domains/task/models.py
import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    FETCHING = "fetching"
    ANALYZING = "analyzing"
    AI_REVIEWING = "ai_reviewing"
    SCORING = "scoring"
    REPORTING = "reporting"
    COMPLETED = "completed"
    FAILED = "failed"


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    repo_url: Mapped[str] = mapped_column(String(512), nullable=False)
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="task_status", create_constraint=True),
        default=TaskStatus.PENDING,
        nullable=False,
    )
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_step: Mapped[str | None] = mapped_column(String(256), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    previous_task_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )
```

```python
# backend/app/domains/task/schemas.py
from datetime import datetime

from pydantic import BaseModel, Field

from app.domains.task.models import TaskStatus


class TaskCreateRequest(BaseModel):
    repo_url: str = Field(..., description="GitHub repository URL")


class TaskResponse(BaseModel):
    id: str
    repo_url: str
    status: TaskStatus
    progress: int
    current_step: str | None
    error_message: str | None
    previous_task_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    items: list[TaskResponse]
    total: int
    page: int
    per_page: int


class ErrorResponse(BaseModel):
    detail: dict


class ErrorDetail(BaseModel):
    code: str
    message: str
    params: dict | None = None
```

- [ ] **Step 4: Run model test to verify it passes**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_domains/test_task/test_models.py -v
```
Expected: PASS

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add Task model, schemas, and TaskStatus enum"
```

---

### Task 3: GitHub URL Parser

**Files:**
- Create: `backend/app/domains/github/__init__.py`
- Create: `backend/app/domains/github/parser.py`
- Create: `backend/tests/test_domains/test_github/__init__.py`
- Create: `backend/tests/test_domains/test_github/test_parser.py`

- [ ] **Step 1: Write the failing parser tests**

```python
# backend/tests/test_domains/test_github/test_parser.py
import pytest
from app.domains.github.parser import parse_github_url, GitHubUrlInfo


def test_parse_valid_github_url():
    """Given a valid GitHub URL, When parsed, Then owner and repo are extracted."""
    result = parse_github_url("https://github.com/owner/repo")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch=None)


def test_parse_url_with_branch():
    """Given a GitHub URL with branch, When parsed, Then branch is extracted."""
    result = parse_github_url("https://github.com/owner/repo/tree/main")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch="main")


def test_parse_invalid_url_not_github():
    """Given a non-GitHub URL, When parsed, Then ValueError is raised."""
    with pytest.raises(ValueError, match="must be a GitHub URL"):
        parse_github_url("https://gitlab.com/owner/repo")


def test_parse_invalid_url_missing_repo():
    """Given a GitHub URL without repo, When parsed, Then ValueError is raised."""
    with pytest.raises(ValueError, match="could not be parsed"):
        parse_github_url("https://github.com/owner")


def test_parse_url_with_git_suffix():
    """Given a GitHub URL with .git suffix, When parsed, Then owner and repo are extracted."""
    result = parse_github_url("https://github.com/owner/repo.git")
    assert result == GitHubUrlInfo(owner="owner", name="repo", branch=None)
```

- [ ] **Step 2: Run parser tests to verify they fail**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_domains/test_github/test_parser.py -v
```
Expected: FAIL — `ModuleNotFoundError: No module named 'app.domains.github'`

- [ ] **Step 3: Write GitHub URL parser**

```python
# backend/app/domains/github/__init__.py
```

```python
# backend/app/domains/github/parser.py
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GitHubUrlInfo:
    owner: str
    name: str
    branch: str | None = None


GITHUB_URL_PATTERN = re.compile(
    r"^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/tree/([^/]+))?(?:/.*)?$"
)


def parse_github_url(url: str) -> GitHubUrlInfo:
    if "github.com" not in url:
        raise ValueError("URL must be a GitHub URL")

    match = GITHUB_URL_PATTERN.match(url)
    if not match:
        raise ValueError(f"GitHub URL could not be parsed: {url}")

    owner, name, branch = match.group(1), match.group(2), match.group(3)
    return GitHubUrlInfo(owner=owner, name=name, branch=branch)
```

- [ ] **Step 4: Run parser tests to verify they pass**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_domains/test_github/test_parser.py -v
```
Expected: 5 PASSED

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add GitHub URL parser with validation"
```

---

### Task 4: Task Domain — Repository & Service

**Files:**
- Create: `backend/app/domains/task/repository.py`
- Create: `backend/app/domains/task/service.py`
- Create: `backend/tests/test_domains/test_task/test_repository.py`
- Create: `backend/tests/test_domains/test_task/test_service.py`

- [ ] **Step 1: Write the failing repository test**

```python
# backend/tests/test_domains/test_task/test_repository.py
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import TaskStatus
from app.domains.task.repository import TaskRepository
from app.domains.task.schemas import TaskCreateRequest


@pytest.mark.asyncio
async def test_create_task_saves_to_database(db_session: AsyncSession):
    """Given a valid create request, When repository.create is called, Then a Task is persisted with PENDING status."""
    repo = TaskRepository(db_session)
    request = TaskCreateRequest(repo_url="https://github.com/test/repo")
    task = await repo.create(request)
    assert task.repo_url == "https://github.com/test/repo"
    assert task.status == TaskStatus.PENDING
    assert task.progress == 0


@pytest.mark.asyncio
async def test_get_task_by_id_returns_task(db_session: AsyncSession):
    """Given a task exists, When repository.get_by_id is called, Then the task is returned."""
    repo = TaskRepository(db_session)
    request = TaskCreateRequest(repo_url="https://github.com/test/repo")
    created = await repo.create(request)
    found = await repo.get_by_id(created.id)
    assert found is not None
    assert found.id == created.id


@pytest.mark.asyncio
async def test_get_task_by_id_returns_none_for_missing(db_session: AsyncSession):
    """Given no task exists, When repository.get_by_id is called, Then None is returned."""
    repo = TaskRepository(db_session)
    found = await repo.get_by_id("nonexistent")
    assert found is None


@pytest.mark.asyncio
async def test_list_tasks_returns_paginated_results(db_session: AsyncSession):
    """Given multiple tasks exist, When repository.list is called, Then paginated results are returned."""
    repo = TaskRepository(db_session)
    for i in range(5):
        request = TaskCreateRequest(repo_url=f"https://github.com/test/repo{i}")
        await repo.create(request)

    items, total = await repo.list(page=1, per_page=2)
    assert total == 5
    assert len(items) == 2
```

- [ ] **Step 2: Run repository tests to verify they fail**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_domains/test_task/test_repository.py -v
```
Expected: FAIL — `ImportError: cannot import name 'TaskRepository'`

- [ ] **Step 3: Write repository and service**

```python
# backend/app/domains/task/repository.py
import math
from typing import Tuple

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import Task
from app.domains.task.schemas import TaskCreateRequest


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, request: TaskCreateRequest) -> Task:
        task = Task(repo_url=request.repo_url)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get_by_id(self, task_id: str) -> Task | None:
        result = await self.session.execute(
            select(Task).where(Task.id == task_id)
        )
        return result.scalar_one_or_none()

    async def list(
        self, page: int = 1, per_page: int = 20
    ) -> Tuple[list[Task], int]:
        count_result = await self.session.execute(select(func.count(Task.id)))
        total = count_result.scalar() or 0

        result = await self.session.execute(
            select(Task)
            .order_by(Task.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        items = list(result.scalars().all())
        return items, total

    async def update_status(
        self,
        task_id: str,
        status: str,
        progress: int | None = None,
        current_step: str | None = None,
        error_message: str | None = None,
    ) -> Task | None:
        task = await self.get_by_id(task_id)
        if task is None:
            return None
        task.status = status  # type: ignore
        if progress is not None:
            task.progress = progress
        if current_step is not None:
            task.current_step = current_step
        if error_message is not None:
            task.error_message = error_message
        await self.session.commit()
        await self.session.refresh(task)
        return task
```

```python
# backend/app/domains/task/service.py
from app.domains.github.parser import GitHubUrlInfo, parse_github_url
from app.domains.task.models import Task
from app.domains.task.repository import TaskRepository
from app.domains.task.schemas import TaskCreateRequest


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def create_task(self, repo_url: str) -> Task:
        repo_info = parse_github_url(repo_url)
        request = TaskCreateRequest(repo_url=repo_url)
        task = await self.repository.create(request)
        return task

    async def get_task(self, task_id: str) -> Task | None:
        return await self.repository.get_by_id(task_id)

    async def list_tasks(self, page: int = 1, per_page: int = 20):
        return await self.repository.list(page=page, per_page=per_page)

    async def retry_task(self, task_id: str) -> Task | None:
        original = await self.repository.get_by_id(task_id)
        if original is None:
            return None
        request = TaskCreateRequest(repo_url=original.repo_url)
        task = await self.repository.create(request)
        task.previous_task_id = original.id
        return task
```

- [ ] **Step 4: Write service test**

```python
# backend/tests/test_domains/test_task/test_service.py
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.task.models import TaskStatus
from app.domains.task.repository import TaskRepository
from app.domains.task.service import TaskService


@pytest.fixture
def service(db_session: AsyncSession) -> TaskService:
    repo = TaskRepository(db_session)
    return TaskService(repo)


@pytest.mark.asyncio
async def test_create_task_with_valid_url(service: TaskService):
    """Given a valid GitHub URL, When service.create_task is called, Then a task is created."""
    task = await service.create_task("https://github.com/owner/repo")
    assert task.status == TaskStatus.PENDING
    assert task.repo_url == "https://github.com/owner/repo"


@pytest.mark.asyncio
async def test_create_task_with_invalid_url_raises_error(service: TaskService):
    """Given an invalid URL, When service.create_task is called, Then ValueError is raised."""
    with pytest.raises(ValueError, match="must be a GitHub URL"):
        await service.create_task("https://gitlab.com/owner/repo")


@pytest.mark.asyncio
async def test_retry_task_creates_new_with_previous_id(service: TaskService):
    """Given a failed task, When service.retry_task is called, Then a new task links to original."""
    original = await service.create_task("https://github.com/owner/repo")
    retried = await service.retry_task(original.id)
    assert retried is not None
    assert retried.previous_task_id == original.id
    assert retried.status == TaskStatus.PENDING
```

- [ ] **Step 5: Run all task domain tests to verify they pass**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_domains/test_task/ -v
```
Expected: 8 PASSED (4 repository + 3 service + 1 model)

- [ ] **Step 6: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add TaskRepository and TaskService with URL validation"
```

---

### Task 5: Task API Routes

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/tasks.py`
- Modify: `backend/app/main.py` (register routers)
- Create: `backend/tests/test_api/test_tasks.py`

- [ ] **Step 1: Write the failing API tests**

```python
# backend/tests/test_api/test_tasks.py
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_task_with_valid_url(client: AsyncClient):
    """Given a valid GitHub URL, When POST /api/tasks, Then 201 with PENDING task."""
    response = await client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["repo_url"] == "https://github.com/owner/repo"
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_task_with_invalid_url(client: AsyncClient):
    """Given a non-GitHub URL, When POST /api/tasks, Then 422 error."""
    response = await client.post("/api/tasks", json={
        "repo_url": "https://gitlab.com/owner/repo"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_task_returns_task(client: AsyncClient):
    """Given a task exists, When GET /api/tasks/{id}, Then 200 with task."""
    create_resp = await client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    response = await client.get(f"/api/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_get_task_not_found(client: AsyncClient):
    """Given no task, When GET /api/tasks/nonexistent, Then 404."""
    response = await client.get("/api/tasks/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_tasks_returns_paginated(client: AsyncClient):
    """Given multiple tasks, When GET /api/tasks, Then paginated list."""
    for i in range(3):
        await client.post("/api/tasks", json={
            "repo_url": f"https://github.com/owner/repo{i}"
        })

    response = await client.get("/api/tasks?page=1&per_page=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_retry_task_creates_new_task(client: AsyncClient):
    """Given a failed task, When POST /api/tasks/{id}/retry, Then 201 with new task linked."""
    create_resp = await client.post("/api/tasks", json={
        "repo_url": "https://github.com/owner/repo"
    })
    task_id = create_resp.json()["id"]

    retry_resp = await client.post(f"/api/tasks/{task_id}/retry")
    assert retry_resp.status_code == 201
    assert retry_resp.json()["previous_task_id"] == task_id
```

- [ ] **Step 2: Run API tests to verify they fail**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_api/test_tasks.py -v
```
Expected: FAIL — `404 Not Found` (routes not registered yet)

- [ ] **Step 3: Write API routes**

```python
# backend/app/api/__init__.py
```

```python
# backend/app/api/tasks.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.domains.task.repository import TaskRepository
from app.domains.task.schemas import TaskCreateRequest, TaskListResponse, TaskResponse
from app.domains.task.service import TaskService

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


def get_task_service(session: AsyncSession = Depends(get_session)) -> TaskService:
    return TaskService(TaskRepository(session))


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(
    body: TaskCreateRequest,
    service: TaskService = Depends(get_task_service),
):
    try:
        task = await service.create_task(body.repo_url)
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=422, detail={
            "code": "INVALID_URL",
            "message": str(e),
            "params": {"repo_url": body.repo_url},
        })


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    service: TaskService = Depends(get_task_service),
):
    items, total = await service.list_tasks(page=page, per_page=per_page)
    return TaskListResponse(
        items=[TaskResponse.model_validate(t) for t in items],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    service: TaskService = Depends(get_task_service),
):
    task = await service.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail={
            "code": "TASK_NOT_FOUND",
            "message": "任务不存在",
        })
    return TaskResponse.model_validate(task)


@router.post("/{task_id}/retry", response_model=TaskResponse, status_code=201)
async def retry_task(
    task_id: str,
    service: TaskService = Depends(get_task_service),
):
    task = await service.retry_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail={
            "code": "TASK_NOT_FOUND",
            "message": "任务不存在",
        })
    return TaskResponse.model_validate(task)
```

Modify main.py to include router:

```python
# backend/app/main.py (modify)
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.tasks import router as tasks_router

app = FastAPI(title="GitHub Health Check", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 4: Run API tests to verify they pass**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_api/test_tasks.py -v
```
Expected: 6 PASSED (all API endpoint tests)

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add task CRUD API endpoints"
```

---

### Task 6: Worker Pipeline (Stub)

**Files:**
- Create: `backend/app/workers/__init__.py`
- Create: `backend/app/workers/worker.py`
- Create: `backend/app/workers/tasks/__init__.py`
- Create: `backend/app/workers/tasks/fetch_repo.py`
- Create: `backend/app/workers/tasks/analyze_code.py`
- Create: `backend/app/workers/tasks/generate_score.py`
- Create: `backend/app/workers/tasks/generate_report.py`
- Create: `backend/tests/test_workers/__init__.py`
- Create: `backend/tests/test_workers/test_pipeline.py`

- [ ] **Step 1: Write the failing worker test**

```python
# backend/tests/test_workers/test_pipeline.py
import pytest
from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report


@pytest.mark.asyncio
async def test_fetch_repo_updates_task_status():
    """Given a task context, When fetch_repo runs, Then it updates status to FETCHING."""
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
```

- [ ] **Step 2: Run worker tests to verify they fail**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_workers/test_pipeline.py -v
```
Expected: FAIL — `ModuleNotFoundError: No module named 'app.workers'`

- [ ] **Step 3: Write worker pipeline (stub)**

```python
# backend/app/workers/__init__.py
```

```python
# backend/app/workers/tasks/__init__.py
```

```python
# backend/app/workers/tasks/fetch_repo.py
import asyncio


async def fetch_repo(ctx: dict) -> dict:
    task_id = ctx.get("task_id")
    update_status = ctx.get("update_status")

    await update_status(ctx, "fetching", 10, "正在获取仓库信息...")
    await asyncio.sleep(0.1)  # Simulated work

    await update_status(ctx, "fetching", 25, "正在克隆仓库代码...")
    await asyncio.sleep(0.1)  # Simulated work

    return {
        "status": "completed",
        "repo_info": {
            "owner": "owner",
            "name": "repo",
            "stars": 100,
            "forks": 10,
        },
    }
```

```python
# backend/app/workers/tasks/analyze_code.py
import asyncio


async def analyze_code(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "analyzing", 30, "正在分析代码结构...")
    await asyncio.sleep(0.1)

    await update_status(ctx, "analyzing", 50, "正在检测安全问题...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "analysis": {
            "total_files": 42,
            "total_lines": 5000,
            "languages": {"Python": 3000, "TypeScript": 2000},
        },
    }
```

```python
# backend/app/workers/tasks/generate_score.py
import asyncio


async def generate_score(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "scoring", 70, "正在计算综合评分...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "score": {
            "total": 85,
            "maturity": 80,
            "quality": 85,
            "activity": 90,
        },
    }
```

```python
# backend/app/workers/tasks/generate_report.py
import asyncio


async def generate_report(ctx: dict) -> dict:
    update_status = ctx.get("update_status")

    await update_status(ctx, "reporting", 90, "正在生成报告...")
    await asyncio.sleep(0.1)

    return {
        "status": "completed",
        "report_url": f"/reports/{ctx.get('task_id')}",
    }
```

```python
# backend/app/workers/worker.py
import asyncio
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory
from app.domains.task.models import TaskStatus
from app.domains.task.repository import TaskRepository
from app.workers.tasks.fetch_repo import fetch_repo
from app.workers.tasks.analyze_code import analyze_code
from app.workers.tasks.generate_score import generate_score
from app.workers.tasks.generate_report import generate_report

PIPELINE = [
    ("fetching", fetch_repo),
    ("analyzing", analyze_code),
    ("scoring", generate_score),
    ("reporting", generate_report),
]


async def update_task_status(
    session: AsyncSession, task_id: str, status: str, progress: int,
    current_step: str | None = None, error: str | None = None,
):
    repo = TaskRepository(session)
    await repo.update_status(
        task_id=task_id,
        status=status,
        progress=progress,
        current_step=current_step,
        error_message=error,
    )


async def run_pipeline(task_id: str):
    state: dict[str, Any] = {}
    context = {"task_id": task_id, "state": state}

    async def update_status(ctx, status, progress, current_step=None, error=None):
        context["current_status"] = status
        context["current_progress"] = progress
        async with async_session_factory() as session:
            await update_task_status(
                session, task_id, status, progress, current_step, error,
            )

    context["update_status"] = update_status

    try:
        # Mark as starting
        await update_status(context, "fetching", 5, "正在初始化分析...")

        for status_name, task_func in PIPELINE:
            context["current_status"] = status_name
            result = await task_func(context)
            state.update(result)

        await update_status(context, "completed", 100, "分析完成")
    except Exception as e:
        async with async_session_factory() as session:
            await update_task_status(
                session, task_id, "failed",
                context.get("current_progress", 0),
                error=str(e),
            )


async def run_worker_loop():
    """Simple loop: poll for PENDING tasks and run pipeline."""
    while True:
        try:
            async with async_session_factory() as session:
                from sqlalchemy import select
                from app.domains.task.models import Task
                result = await session.execute(
                    select(Task).where(Task.status == TaskStatus.PENDING)
                    .limit(1)
                )
                task = result.scalar_one_or_none()
                if task:
                    asyncio.create_task(run_pipeline(task.id))
        except Exception:
            pass
        await asyncio.sleep(2)
```

- [ ] **Step 4: Run worker tests to verify they pass**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/test_workers/test_pipeline.py -v
```
Expected: 2 PASSED

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add ARQ worker pipeline with stub analysis tasks"
```

---

### Task 7: Frontend Scaffold

**Files:** (entire frontend directory created via Vite)

- [ ] **Step 1: Scaffold Vite React TypeScript project**

```bash
cd /e/claude-code-1.10.4/github-health-check
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm install react-router-dom @tanstack/react-query
npm install -D tailwindcss @tailwindcss/vite
```

- [ ] **Step 2: Configure Tailwind CSS**

```typescript
// frontend/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    },
  },
})
```

```css
/* frontend/src/index.css */
@import "tailwindcss";
```

- [ ] **Step 3: Set up main.tsx with providers**

```typescript
// frontend/src/main.tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'
import './index.css'

const queryClient = new QueryClient()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </StrictMode>,
)
```

- [ ] **Step 4: Verify frontend builds**

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npx tsc --noEmit
npx vite build
```
Expected: Build succeeds with no errors

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: scaffold React frontend with Vite, Tailwind, TanStack Query"
```

---

### Task 8: Frontend — Types & API Client

**Files:**
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/services/api.ts`

- [ ] **Step 1: Write type definitions**

```typescript
// frontend/src/types/index.ts
export type TaskStatus =
  | 'pending'
  | 'fetching'
  | 'analyzing'
  | 'ai_reviewing'
  | 'scoring'
  | 'reporting'
  | 'completed'
  | 'failed';

export interface Task {
  id: string;
  repo_url: string;
  status: TaskStatus;
  progress: number;
  current_step: string | null;
  error_message: string | null;
  previous_task_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  page: number;
  per_page: number;
}

export interface CreateTaskRequest {
  repo_url: string;
}
```

- [ ] **Step 2: Write API client**

```typescript
// frontend/src/services/api.ts
import type { Task, TaskListResponse, CreateTaskRequest } from '../types';

const BASE_URL = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(error.detail?.message || error.detail || 'Request failed');
  }
  return response.json();
}

export const api = {
  createTask(data: CreateTaskRequest): Promise<Task> {
    return request<Task>('/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  getTask(id: string): Promise<Task> {
    return request<Task>(`/tasks/${id}`);
  },

  listTasks(page = 1, perPage = 20): Promise<TaskListResponse> {
    return request<TaskListResponse>(`/tasks?page=${page}&per_page=${perPage}`);
  },

  retryTask(id: string): Promise<Task> {
    return request<Task>(`/tasks/${id}/retry`, { method: 'POST' });
  },
};
```

- [ ] **Step 3: Write frontend test for API client**

```typescript
// frontend/src/services/__tests__/api.test.ts
import { describe, it, expect, vi, beforeEach } from 'vitest';

const mockFetch = vi.fn();
global.fetch = mockFetch;

describe('api', () => {
  beforeEach(() => {
    mockFetch.mockReset();
  });

  it('createTask sends POST request and returns task', async () => {
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({ id: '1', repo_url: 'https://github.com/a/b', status: 'pending' }),
    });

    const { api } = await import('../api');
    const result = await api.createTask({ repo_url: 'https://github.com/a/b' });
    expect(result.id).toBe('1');
    expect(mockFetch).toHaveBeenCalledWith('/api/tasks', expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ repo_url: 'https://github.com/a/b' }),
    }));
  });
});
```

```typescript
// frontend/vitest.config.ts (or add to vite.config.ts)
```

- [ ] **Step 4: Install vitest and run tests**

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npm install -D vitest
npx vitest run --reporter=verbose
```
Expected: 1 PASSED (API client test)

---

### Task 9: Frontend — HomePage & URL Input

**Files:**
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/pages/HomePage.tsx`
- Create: `frontend/src/components/UrlInputForm.tsx`
- Create: `frontend/src/hooks/useTask.ts`

- [ ] **Step 1: Write App with routes**

```typescript
// frontend/src/App.tsx
import { Routes, Route } from 'react-router-dom'
import HomePage from './pages/HomePage'
import TaskDetailPage from './pages/TaskDetailPage'
import HistoryPage from './pages/HistoryPage'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto px-4 py-4 flex items-center justify-between">
          <a href="/" className="text-xl font-bold text-gray-900">
            GitHub Health Check
          </a>
          <nav className="flex gap-4 text-sm text-gray-600">
            <a href="/" className="hover:text-gray-900">首页</a>
            <a href="/history" className="hover:text-gray-900">历史记录</a>
          </nav>
        </div>
      </header>
      <main className="max-w-4xl mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/tasks/:id" element={<TaskDetailPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>
    </div>
  )
}
```

- [ ] **Step 2: Write useTask hook**

```typescript
// frontend/src/hooks/useTask.ts
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../services/api'
import type { CreateTaskRequest } from '../types'

export function useCreateTask() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: CreateTaskRequest) => api.createTask(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    },
  })
}

export function useTask(id: string | undefined) {
  return useQuery({
    queryKey: ['task', id],
    queryFn: () => api.getTask(id!),
    enabled: !!id,
    refetchInterval: (query) => {
      const task = query.state.data
      if (!task) return 3000
      if (task.status === 'completed' || task.status === 'failed') return false
      return 2000
    },
  })
}

export function useTaskList(page = 1) {
  return useQuery({
    queryKey: ['tasks', page],
    queryFn: () => api.listTasks(page),
  })
}

export function useRetryTask() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.retryTask(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
    },
  })
}
```

- [ ] **Step 3: Write UrlInputForm component**

```typescript
// frontend/src/components/UrlInputForm.tsx
import { useState } from 'react'

interface Props {
  onSubmit: (url: string) => void
  isLoading: boolean
}

const GITHUB_URL_REGEX = /^https?:\/\/github\.com\/[^/]+\/[^/]+/

export default function UrlInputForm({ onSubmit, isLoading }: Props) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!url.trim()) {
      setError('请输入 GitHub 仓库地址')
      return
    }

    if (!GITHUB_URL_REGEX.test(url.trim())) {
      setError('请输入有效的 GitHub 仓库地址，例如：https://github.com/owner/repo')
      return
    }

    onSubmit(url.trim())
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="repo-url" className="block text-sm font-medium text-gray-700 mb-1">
          GitHub 仓库地址
        </label>
        <input
          id="repo-url"
          type="text"
          value={url}
          onChange={(e) => { setUrl(e.target.value); setError(null) }}
          placeholder="https://github.com/owner/repo"
          className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none text-base"
          disabled={isLoading}
        />
        {error && (
          <p className="mt-2 text-sm text-red-600">{error}</p>
        )}
      </div>
      <button
        type="submit"
        disabled={isLoading}
        className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {isLoading ? '正在创建分析任务...' : '开始体检'}
      </button>
    </form>
  )
}
```

- [ ] **Step 4: Write HomePage**

```typescript
// frontend/src/pages/HomePage.tsx
import { useNavigate } from 'react-router-dom'
import UrlInputForm from '../components/UrlInputForm'
import { useCreateTask } from '../hooks/useTask'

export default function HomePage() {
  const navigate = useNavigate()
  const createTask = useCreateTask()

  const handleSubmit = (url: string) => {
    createTask.mutate(
      { repo_url: url },
      {
        onSuccess: (task) => {
          navigate(`/tasks/${task.id}`)
        },
      },
    )
  }

  return (
    <div className="max-w-2xl mx-auto text-center py-12">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">
        GitHub 仓库健康体检
      </h1>
      <p className="text-lg text-gray-600 mb-8">
        输入 GitHub 仓库地址，一键分析项目质量、工程成熟度、社区活跃度
      </p>
      <div className="bg-white rounded-xl shadow-sm border p-6">
        <UrlInputForm
          onSubmit={handleSubmit}
          isLoading={createTask.isPending}
        />
      </div>
      {createTask.isError && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm">
          {createTask.error?.message || '创建任务失败，请稍后重试'}
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 5: Build and verify**

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npx tsc --noEmit
npx vite build
```
Expected: Build succeeds

- [ ] **Step 6: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add HomePage with URL input form and task creation"
```

---

### Task 10: Frontend — Task Detail Page

**Files:**
- Create: `frontend/src/pages/TaskDetailPage.tsx`
- Create: `frontend/src/components/TaskStatusCard.tsx`
- Create: `frontend/src/components/ProgressBar.tsx`

- [ ] **Step 1: Write ProgressBar component**

```typescript
// frontend/src/components/ProgressBar.tsx
interface Props {
  progress: number
  currentStep: string | null
  status: string
}

const STATUS_LABELS: Record<string, string> = {
  pending: '等待中',
  fetching: '获取仓库信息',
  analyzing: '分析代码中',
  ai_reviewing: 'AI 评审中',
  scoring: '评分计算中',
  reporting: '生成报告中',
  completed: '分析完成',
  failed: '分析失败',
}

const STATUS_COLORS: Record<string, string> = {
  pending: 'bg-gray-400',
  fetching: 'bg-blue-500',
  analyzing: 'bg-blue-500',
  ai_reviewing: 'bg-purple-500',
  scoring: 'bg-orange-500',
  reporting: 'bg-orange-500',
  completed: 'bg-green-500',
  failed: 'bg-red-500',
}

export default function ProgressBar({ progress, currentStep, status }: Props) {
  const barColor = STATUS_COLORS[status] || 'bg-blue-500'

  return (
    <div className="space-y-2">
      <div className="flex justify-between text-sm text-gray-600">
        <span>{currentStep || STATUS_LABELS[status] || status}</span>
        <span className="font-medium">{progress}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2.5 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ${barColor}`}
          style={{ width: `${Math.max(progress, 5)}%` }}
        />
      </div>
    </div>
  )
}
```

- [ ] **Step 2: Write TaskStatusCard component**

```typescript
// frontend/src/components/TaskStatusCard.tsx
import type { Task } from '../types'
import ProgressBar from './ProgressBar'

interface Props {
  task: Task
  onRetry?: () => void
  isRetrying?: boolean
}

export default function TaskStatusCard({ task, onRetry, isRetrying }: Props) {
  const isFinished = task.status === 'completed' || task.status === 'failed'

  return (
    <div className="bg-white rounded-xl shadow-sm border p-6 space-y-4">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <h2 className="text-lg font-semibold text-gray-900 break-all">
            {task.repo_url}
          </h2>
          <p className="text-sm text-gray-500">
            Task ID: {task.id}
          </p>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium ${
          task.status === 'completed' ? 'bg-green-100 text-green-800' :
          task.status === 'failed' ? 'bg-red-100 text-red-800' :
          task.status === 'pending' ? 'bg-gray-100 text-gray-800' :
          'bg-blue-100 text-blue-800'
        }`}>
          {task.status}
        </span>
      </div>

      {!isFinished && (
        <ProgressBar
          progress={task.progress}
          currentStep={task.current_step}
          status={task.status}
        />
      )}

      {task.status === 'completed' && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 text-green-700 text-sm">
          分析完成！查看报告功能即将上线
        </div>
      )}

      {task.error_message && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700 text-sm">
          <p className="font-medium mb-1">错误信息：</p>
          <p>{task.error_message}</p>
        </div>
      )}

      {task.status === 'failed' && onRetry && (
        <button
          onClick={onRetry}
          disabled={isRetrying}
          className="w-full py-2 px-4 bg-orange-600 text-white rounded-lg font-medium hover:bg-orange-700 disabled:opacity-50 transition-colors"
        >
          {isRetrying ? '正在重新分析...' : '重新分析'}
        </button>
      )}
    </div>
  )
}
```

- [ ] **Step 3: Write TaskDetailPage**

```typescript
// frontend/src/pages/TaskDetailPage.tsx
import { useParams, useNavigate } from 'react-router-dom'
import { useTask, useRetryTask } from '../hooks/useTask'
import TaskStatusCard from '../components/TaskStatusCard'

export default function TaskDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: task, isLoading, isError } = useTask(id)
  const retryTask = useRetryTask()

  const handleRetry = () => {
    if (!task) return
    retryTask.mutate(task.id, {
      onSuccess: (newTask) => {
        navigate(`/tasks/${newTask.id}`)
      },
    })
  }

  if (isLoading) {
    return (
      <div className="text-center py-12 text-gray-500">
        加载中...
      </div>
    )
  }

  if (isError || !task) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-semibold text-gray-900 mb-2">任务不存在</h2>
        <p className="text-gray-500 mb-4">请检查任务 ID 是否正确</p>
        <a href="/" className="text-blue-600 hover:underline">返回首页</a>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto py-8 space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">分析任务详情</h1>
      <TaskStatusCard
        task={task}
        onRetry={handleRetry}
        isRetrying={retryTask.isPending}
      />
      {task.previous_task_id && (
        <p className="text-sm text-gray-500 text-center">
          这是重新分析的任务。
          <a
            href={`/tasks/${task.previous_task_id}`}
            className="text-blue-600 hover:underline ml-1"
          >
            查看原始任务
          </a>
        </p>
      )}
    </div>
  )
}
```

- [ ] **Step 4: Build and verify**

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npx tsc --noEmit
npx vite build
```
Expected: Build succeeds

- [ ] **Step 5: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add TaskDetailPage with progress bar and retry"
```

---

### Task 11: Frontend — History Page

**Files:**
- Create: `frontend/src/pages/HistoryPage.tsx`
- Create: `frontend/src/components/HistoryList.tsx`

- [ ] **Step 1: Write HistoryList component**

```typescript
// frontend/src/components/HistoryList.tsx
import type { Task } from '../types'

interface Props {
  tasks: Task[]
  page: number
  total: number
  perPage: number
  onPageChange: (page: number) => void
}

export default function HistoryList({ tasks, page, total, perPage, onPageChange }: Props) {
  const totalPages = Math.ceil(total / perPage)

  if (tasks.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        暂无分析记录
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="space-y-3">
        {tasks.map((task) => (
          <a
            key={task.id}
            href={`/tasks/${task.id}`}
            className="block bg-white border rounded-lg p-4 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div className="flex-1 min-w-0 mr-4">
                <p className="text-sm font-medium text-gray-900 truncate">
                  {task.repo_url}
                </p>
                <p className="text-xs text-gray-500 mt-1">
                  {new Date(task.created_at).toLocaleString('zh-CN')}
                </p>
              </div>
              <span className={`shrink-0 px-2.5 py-0.5 rounded-full text-xs font-medium ${
                task.status === 'completed' ? 'bg-green-100 text-green-800' :
                task.status === 'failed' ? 'bg-red-100 text-red-800' :
                'bg-blue-100 text-blue-800'
              }`}>
                {task.status === 'completed' ? '已完成' :
                 task.status === 'failed' ? '失败' : '分析中'}
              </span>
            </div>
          </a>
        ))}
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-4">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="px-3 py-1.5 text-sm border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            上一页
          </button>
          <span className="text-sm text-gray-600">
            {page} / {totalPages}
          </span>
          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="px-3 py-1.5 text-sm border rounded-md disabled:opacity-50 hover:bg-gray-50"
          >
            下一页
          </button>
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 2: Write HistoryPage**

```typescript
// frontend/src/pages/HistoryPage.tsx
import { useState } from 'react'
import { useTaskList } from '../hooks/useTask'
import HistoryList from '../components/HistoryList'

const PER_PAGE = 20

export default function HistoryPage() {
  const [page, setPage] = useState(1)
  const { data, isLoading, isError } = useTaskList(page)

  return (
    <div className="max-w-2xl mx-auto py-8">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">历史记录</h1>

      {isLoading && (
        <div className="text-center py-12 text-gray-500">加载中...</div>
      )}

      {isError && (
        <div className="text-center py-12">
          <p className="text-red-600 mb-4">加载失败</p>
          <button
            onClick={() => setPage(1)}
            className="text-blue-600 hover:underline"
          >
            重试
          </button>
        </div>
      )}

      {data && (
        <HistoryList
          tasks={data.items}
          page={page}
          total={data.total}
          perPage={PER_PAGE}
          onPageChange={setPage}
        />
      )}
    </div>
  )
}
```

- [ ] **Step 3: Build and verify**

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npx tsc --noEmit
npx vite build
```
Expected: Build succeeds

- [ ] **Step 4: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "feat: add HistoryPage with paginated task list"
```

---

### Task 12: Docker Compose & Integration

**Files:**
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `.env.example`
- Modify: `backend/app/main.py` (add startup worker event)

- [ ] **Step 1: Write Docker Compose**

```yaml
# docker-compose.yml
version: "3.8"

services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: gh_health
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:postgres@db:5432/gh_health
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app
      - repo_cache:/tmp/repo_cache

volumes:
  pgdata:
  repo_cache:
```

- [ ] **Step 2: Write Dockerfile**

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

- [ ] **Step 3: Write .env.example**

```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/gh_health
REDIS_URL=redis://localhost:6379/0
GITHUB_TOKEN=
```

- [ ] **Step 4: Write Makefile for convenience**

```makefile
# Makefile
.PHONY: dev-backend dev-frontend test-backend test-frontend

dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npx vite --port 5173

test-backend:
	cd backend && python -m pytest tests/ -v

test-frontend:
	cd frontend && npx vitest run

install-backend:
	cd backend && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

docker-up:
	docker compose up -d

docker-down:
	docker compose down
```

- [ ] **Step 5: Run full test suite**

```bash
cd /e/claude-code-1.10.4/github-health-check/backend
python -m pytest tests/ -v
```
Expected: All tests pass (health + parser + model + repo + service + API + workers)

```bash
cd /e/claude-code-1.10.4/github-health-check/frontend
npx vitest run
```
Expected: All tests pass

- [ ] **Step 6: Commit**

```bash
cd /e/claude-code-1.10.4/github-health-check
git add -A
git commit -m "chore: add Docker Compose, Makefile, and project configuration"
```

---

## Spec Coverage Check

| Spec Section | Tasks Covering It |
|---|---|
| POST /api/tasks — create task with valid URL | Task 4 (service), Task 5 (API route) |
| POST /api/tasks — invalid URL → 422 | Task 4 (service test), Task 5 (API test) |
| GET /api/tasks/{id} — get task status | Task 5 (API route) |
| GET /api/tasks — paginated history | Task 5 (API route), Task 11 (frontend) |
| POST /api/tasks/{id}/retry — retry failed task | Task 4 (service), Task 5 (API route) |
| Worker pipeline — status transitions | Task 6 (workers) |
| GitHub URL parsing & validation | Task 3 (parser) |
| Frontend URL input form | Task 9 (UrlInputForm) |
| Frontend task detail with progress | Task 10 (TaskDetailPage) |
| Frontend history page | Task 11 (HistoryPage) |
| Docker compose deployment | Task 12 |

No gaps found. All spec requirements map to at least one task.
