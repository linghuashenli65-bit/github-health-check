import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.report.models import Report


class ReportRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        task_id: str,
        report_data: dict | None = None,
    ) -> Report:
        stmt = (
            pg_insert(Report)
            .values(
                id=str(uuid.uuid4()),
                task_id=task_id,
                report_data=report_data or {},
            )
            .on_conflict_do_update(
                index_elements=["task_id"],
                set_={
                    "report_data": report_data or {},
                },
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()
        result = await self.session.execute(
            select(Report).where(Report.task_id == task_id)
        )
        return result.scalar_one()

    async def get_by_task_id(self, task_id: str) -> Report | None:
        result = await self.session.execute(
            select(Report).where(Report.task_id == task_id)
        )
        return result.scalar_one_or_none()
