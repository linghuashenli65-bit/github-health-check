from datetime import datetime

from pydantic import BaseModel


class ReportResponse(BaseModel):
    id: str
    task_id: str
    report_data: dict
    generated_at: datetime

    model_config = {"from_attributes": True}
