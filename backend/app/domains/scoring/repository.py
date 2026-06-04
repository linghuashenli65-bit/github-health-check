import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.scoring.models import ScoreResult


class ScoreRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        task_id: str,
        overall_score: float,
        maturity_level: str,
        dimensions: dict | None = None,
    ) -> ScoreResult:
        stmt = (
            pg_insert(ScoreResult)
            .values(
                id=str(uuid.uuid4()),
                task_id=task_id,
                overall_score=overall_score,
                maturity_level=maturity_level,
                dimensions=dimensions or {},
            )
            .on_conflict_do_update(
                index_elements=["task_id"],
                set_={
                    "overall_score": overall_score,
                    "maturity_level": maturity_level,
                    "dimensions": dimensions or {},
                },
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()
        result = await self.session.execute(
            select(ScoreResult).where(ScoreResult.task_id == task_id)
        )
        return result.scalar_one()

    async def get_by_task_id(self, task_id: str) -> ScoreResult | None:
        result = await self.session.execute(
            select(ScoreResult).where(ScoreResult.task_id == task_id)
        )
        return result.scalar_one_or_none()
