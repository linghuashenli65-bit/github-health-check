import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import TypeDecorator

from app.core.database import Base


class NaiveDateTime(TypeDecorator):
    """DateTime that silently strips timezone info before reaching the driver.

    PostgreSQL TIMESTAMP WITHOUT TIME ZONE rejects timezone-aware values.
    This guard ensures no aware datetime can ever reach the column, no matter
    which code path produced it.
    """
    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None and hasattr(value, "tzinfo") and value.tzinfo is not None:
            return value.replace(tzinfo=None)
        return value


class Repository(Base):
    __tablename__ = "repositories"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    task_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("tasks.id"), nullable=False, unique=True
    )
    owner: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(512), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_branch: Mapped[str] = mapped_column(String(255), default="main")
    license_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    stars: Mapped[int] = mapped_column(Integer, default=0)
    forks: Mapped[int] = mapped_column(Integer, default=0)
    watchers: Mapped[int] = mapped_column(Integer, default=0)
    open_issues: Mapped[int] = mapped_column(Integer, default=0)
    language: Mapped[str | None] = mapped_column(String(128), nullable=True)
    repo_created_at: Mapped[datetime | None] = mapped_column(NaiveDateTime, nullable=True)
    repo_updated_at: Mapped[datetime | None] = mapped_column(NaiveDateTime, nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(
        NaiveDateTime, server_default=func.now(), nullable=False
    )
