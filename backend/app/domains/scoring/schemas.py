from datetime import datetime

from pydantic import BaseModel


class DimensionScore(BaseModel):
    name: str
    score: float
    weight: float
    weighted_score: float
    details: dict | None = None


class ScoreResponse(BaseModel):
    id: str
    task_id: str
    overall_score: float
    maturity_level: str
    dimensions: list[DimensionScore]
    scored_at: datetime

    model_config = {"from_attributes": True}
