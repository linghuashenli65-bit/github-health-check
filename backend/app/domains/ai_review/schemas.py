from datetime import datetime

from pydantic import BaseModel


class InterviewQuestion(BaseModel):
    category: str
    question: str
    difficulty: str
    relevance: str
    source: str | None = None


class TechnicalSkillScore(BaseModel):
    skill: str
    score: int
    description: str


class RecruitmentEvaluation(BaseModel):
    overall_recommendation: str
    technical_summary: str
    role_fit: list[str]
    strengths: list[str]
    concerns: list[str]
    skill_scores: list[TechnicalSkillScore]
    recommended_roles: list[str]


class AIReviewResponse(BaseModel):
    id: str
    task_id: str
    interview_questions: list[InterviewQuestion]
    recruitment_evaluation: RecruitmentEvaluation | None = None
    reviewed_at: datetime

    model_config = {"from_attributes": True}
