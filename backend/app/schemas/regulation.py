import uuid
from datetime import date, datetime

from pydantic import BaseModel


class RegulationResponse(BaseModel):
    id: uuid.UUID
    name: str
    short_name: str | None
    version: str | None
    effective_date: date | None
    source_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class RegulationListResponse(BaseModel):
    regulations: list[RegulationResponse]
    total: int
