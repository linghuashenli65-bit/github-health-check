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
