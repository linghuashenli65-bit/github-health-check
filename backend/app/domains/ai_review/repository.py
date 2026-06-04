import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.ai_review.models import AIReview


class AIReviewRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        task_id: str,
        interview_questions: dict | None = None,
        recruitment_evaluation: dict | None = None,
    ) -> AIReview:
        stmt = (
            pg_insert(AIReview)
            .values(
                id=str(uuid.uuid4()),
                task_id=task_id,
                interview_questions=interview_questions or {},
                recruitment_evaluation=recruitment_evaluation or {},
            )
            .on_conflict_do_update(
                index_elements=["task_id"],
                set_={
                    "interview_questions": interview_questions or {},
                    "recruitment_evaluation": recruitment_evaluation or {},
                },
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()
        result = await self.session.execute(
            select(AIReview).where(AIReview.task_id == task_id)
        )
        return result.scalar_one()

    async def get_by_task_id(self, task_id: str) -> AIReview | None:
        result = await self.session.execute(
            select(AIReview).where(AIReview.task_id == task_id)
        )
        return result.scalar_one_or_none()
