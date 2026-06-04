import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.analysis.models import AnalysisResult


class AnalysisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        task_id: str,
        tech_stack: dict | None = None,
        engineering: dict | None = None,
        code_quality: dict | None = None,
        security: dict | None = None,
        ai_analysis: dict | None = None,
    ) -> AnalysisResult:
        stmt = (
            pg_insert(AnalysisResult)
            .values(
                id=str(uuid.uuid4()),
                task_id=task_id,
                tech_stack=tech_stack or {},
                engineering=engineering or {},
                code_quality=code_quality,
                security=security,
                ai_analysis=ai_analysis,
            )
            .on_conflict_do_update(
                index_elements=["task_id"],
                set_={
                    "tech_stack": tech_stack or {},
                    "engineering": engineering or {},
                    "code_quality": code_quality,
                    "security": security,
                    "ai_analysis": ai_analysis,
                },
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()
        # Fetch the row we just upserted
        result = await self.session.execute(
            select(AnalysisResult).where(AnalysisResult.task_id == task_id)
        )
        return result.scalar_one()

    async def get_by_task_id(self, task_id: str) -> AnalysisResult | None:
        result = await self.session.execute(
            select(AnalysisResult).where(AnalysisResult.task_id == task_id)
        )
        return result.scalar_one_or_none()
