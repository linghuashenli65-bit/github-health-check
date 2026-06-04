from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.exceptions import AIReviewNotFoundError
from app.domains.ai_review.repository import AIReviewRepository
from app.domains.ai_review.schemas import AIReviewResponse, InterviewQuestion, RecruitmentEvaluation, TechnicalSkillScore

router = APIRouter(prefix="/api/ai-review", tags=["ai_review"])


@router.get("/{task_id}", response_model=AIReviewResponse)
async def get_ai_review(
    task_id: str,
    session: AsyncSession = Depends(get_session),
):
    repo = AIReviewRepository(session)
    result = await repo.get_by_task_id(task_id)
    if result is None:
        raise AIReviewNotFoundError()

    # Transform stored data
    questions_data = result.interview_questions
    questions = questions_data.get("questions", []) if isinstance(questions_data, dict) else []

    rec_eval = None
    eval_data = result.recruitment_evaluation
    if eval_data and isinstance(eval_data, dict) and eval_data.get("skill_scores"):
        skill_scores = [TechnicalSkillScore(**s) for s in eval_data["skill_scores"]]
        rec_eval = RecruitmentEvaluation(
            overall_recommendation=eval_data.get("overall_recommendation", ""),
            technical_summary=eval_data.get("technical_summary", ""),
            role_fit=eval_data.get("role_fit", []),
            strengths=eval_data.get("strengths", []),
            concerns=eval_data.get("concerns", []),
            skill_scores=skill_scores,
            recommended_roles=eval_data.get("recommended_roles", []),
        )

    return AIReviewResponse(
        id=result.id,
        task_id=result.task_id,
        interview_questions=[InterviewQuestion(**q) for q in questions],
        recruitment_evaluation=rec_eval,
        reviewed_at=result.reviewed_at,
    )
