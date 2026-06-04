from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import ScoreNotFoundError
from app.domains.scoring.repository import ScoreRepository
from app.domains.scoring.schemas import ScoreResponse

router = APIRouter(prefix="/api/score", tags=["score"])


@router.get("/{task_id}", response_model=ScoreResponse)
async def get_score(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = ScoreRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise ScoreNotFoundError()
    return ScoreResponse.model_validate(result)
