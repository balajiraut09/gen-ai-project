from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ChunkMetadata(BaseModel):
    chunk_id: str
    document_id: str
    page: int = 1
    text: str
    score: float | None = None
    bbox: list[float] | None = None


class DocumentMetadataResponse(BaseModel):
    id: str
    filename: str
    sha256: str
    pages: int
    upload_time: datetime
    status: str
    summary: str | None = None


class UploadResponse(BaseModel):
    documents: list[DocumentMetadataResponse]


class QueryFilters(BaseModel):
    document_ids: list[str] | None = None


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    mode: str = Field(default="qa", pattern="^(qa|summary|extract)$")
    filters: QueryFilters | None = None


class QueryResponse(BaseModel):
    answer: str
    data: dict[str, Any]
    sources: list[ChunkMetadata]
    confidence: float
    request_id: str
