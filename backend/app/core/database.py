from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=False)
async_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_session() -> AsyncSession:
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


# ---------------------------------------------------------------------------
# Timezone guard strategy: instead of relying on SQLAlchemy events (which
# are unreliable across async/sync engine boundaries), every repository
# method that stores a datetime MUST call _naive() or equivalent to strip
# tzinfo BEFORE the value enters the ORM.  See app.domains.github.repository
# for the canonical pattern.
# ---------------------------------------------------------------------------
