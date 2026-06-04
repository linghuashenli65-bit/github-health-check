from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import AnalysisNotFoundError
from app.domains.analysis.repository import AnalysisRepository
from app.domains.analysis.schemas import AnalysisResponse

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.get("/{task_id}", response_model=AnalysisResponse)
async def get_analysis(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = AnalysisRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise AnalysisNotFoundError()
    return AnalysisResponse.model_validate(result)
