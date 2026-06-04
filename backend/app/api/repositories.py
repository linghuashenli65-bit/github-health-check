from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import RepositoryNotFoundError
from app.domains.github.repository import GitHubRepository
from app.domains.github.schemas import RepositoryResponse

router = APIRouter(prefix="/api/repositories", tags=["repositories"])


@router.get("/{task_id}", response_model=RepositoryResponse)
async def get_repository(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo_repo = GitHubRepository(session)
    repo = await repo_repo.get_by_task_id(task_id)
    if repo is None:
        raise RepositoryNotFoundError()
    return RepositoryResponse.model_validate(repo)
