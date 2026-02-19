import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class AnalysisCreate(BaseModel):
    document_id: uuid.UUID
    chapter_key: str | None = None


class GapItemResponse(BaseModel):
    id: uuid.UUID
    document_section: str | None
    regulation_reference: str | None
    status: str
    risk_level: str
    gap_description: str | None
    recommendation: str | None
    chapter_group: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    status: str
    chapter_key: str | None = None
    overall_score: Decimal | None
    summary: str | None
    created_at: datetime
    completed_at: datetime | None
    gaps: list[GapItemResponse] = []

    model_config = {"from_attributes": True}


class AnalysisListResponse(BaseModel):
    analyses: list[AnalysisResponse]
    total: int
