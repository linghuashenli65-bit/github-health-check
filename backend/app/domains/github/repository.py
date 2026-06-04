import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domains.github.models import Repository


def _naive(dt: str | datetime | None) -> datetime | None:
    """Ensure datetime is naive (no tzinfo) for storage."""
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.replace(tzinfo=None)
    return datetime.fromisoformat(dt).replace(tzinfo=None)


class GitHubRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        task_id: str,
        owner: str,
        name: str,
        full_name: str,
        description: str | None = None,
        default_branch: str = "main",
        license_name: str | None = None,
        stars: int = 0,
        forks: int = 0,
        watchers: int = 0,
        open_issues: int = 0,
        language: str | None = None,
        repo_created_at: str | datetime | None = None,
        repo_updated_at: str | datetime | None = None,
    ) -> Repository:
        stmt = (
            pg_insert(Repository)
            .values(
                id=str(uuid.uuid4()),
                task_id=task_id,
                owner=owner,
                name=name,
                full_name=full_name,
                description=description,
                default_branch=default_branch,
                license_name=license_name,
                stars=stars,
                forks=forks,
                watchers=watchers,
                open_issues=open_issues,
                language=language,
                repo_created_at=_naive(repo_created_at),
                repo_updated_at=_naive(repo_updated_at),
            )
            .on_conflict_do_update(
                index_elements=["task_id"],
                set_={
                    "owner": owner,
                    "name": name,
                    "full_name": full_name,
                    "description": description,
                    "default_branch": default_branch,
                    "license_name": license_name,
                    "stars": stars,
                    "forks": forks,
                    "watchers": watchers,
                    "open_issues": open_issues,
                    "language": language,
                    "repo_created_at": _naive(repo_created_at),
                    "repo_updated_at": _naive(repo_updated_at),
                },
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()
        result = await self.session.execute(
            select(Repository).where(Repository.task_id == task_id)
        )
        return result.scalar_one()

    async def get_by_task_id(self, task_id: str) -> Repository | None:
        result = await self.session.execute(
            select(Repository).where(Repository.task_id == task_id)
        )
        return result.scalar_one_or_none()
