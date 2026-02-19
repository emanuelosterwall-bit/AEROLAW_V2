import uuid
from datetime import datetime

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: uuid.UUID
    filename: str
    original_name: str
    file_type: str
    file_size_bytes: int
    document_type: str | None
    status: str
    error_message: str | None
    chunk_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int


class ChapterInfo(BaseModel):
    key: str
    title: str
    chunk_count: int
    estimated_tokens: int


class ChapterListResponse(BaseModel):
    document_id: uuid.UUID
    chapters: list[ChapterInfo]
    total: int
