from datetime import datetime

from pydantic import BaseModel


class RepositoryResponse(BaseModel):
    id: str
    task_id: str
    owner: str
    name: str
    full_name: str
    description: str | None
    default_branch: str
    license_name: str | None
    stars: int
    forks: int
    watchers: int
    open_issues: int
    language: str | None
    repo_created_at: datetime | None
    repo_updated_at: datetime | None
    fetched_at: datetime

    model_config = {"from_attributes": True}


class CommunityMetricsResponse(BaseModel):
    stars: int
    forks: int
    watchers: int
    open_issues: int
    open_prs: int
    subscribers_count: int | None = None
