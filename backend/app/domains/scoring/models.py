import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ScoreResult(Base):
    __tablename__ = "score_results"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    task_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("tasks.id"), nullable=False, unique=True
    )
    overall_score: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    maturity_level: Mapped[str] = mapped_column(String(20), nullable=False, default="initial")
    dimensions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    scored_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
