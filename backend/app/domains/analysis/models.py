import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    task_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("tasks.id"), nullable=False, unique=True
    )
    tech_stack: Mapped[dict] = mapped_column(
        JSON, default=dict, nullable=False
    )
    engineering: Mapped[dict] = mapped_column(
        JSON, default=dict, nullable=False
    )
    code_quality: Mapped[dict | None] = mapped_column(
        JSON, default=None, nullable=True
    )
    security: Mapped[dict | None] = mapped_column(
        JSON, default=None, nullable=True
    )
    ai_analysis: Mapped[dict | None] = mapped_column(
        JSON, default=None, nullable=True
    )
    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
