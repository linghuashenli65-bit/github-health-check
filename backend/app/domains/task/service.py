from app.domains.github.parser import parse_github_url
from app.domains.task.models import Task
from app.domains.task.repository import TaskRepository
from app.domains.task.schemas import TaskCreateRequest


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    async def create_task(self, repo_url: str, enqueue: bool = True) -> Task:
        parse_github_url(repo_url)  # Validate URL
        request = TaskCreateRequest(repo_url=repo_url)
        task = await self.repository.create(request)
        if enqueue:
            try:
                from app.workers.arq_client import enqueue_task
                await enqueue_task(task.id, repo_url)
            except Exception:
                pass  # ARQ unavailable — fallback to polling worker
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
        task = await self.repository.create(request, previous_task_id=original.id)
        return task
