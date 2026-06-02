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
