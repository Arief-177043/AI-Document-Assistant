import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class DocumentOut(BaseModel):
    id: uuid.UUID
    filename: str
    content_type: str
    size_bytes: int
    status: str
    error_message: Optional[str] = None
    created_at: datetime
    chunk_count: int = 0

    class Config:
        from_attributes = True


class DocumentListOut(BaseModel):
    documents: List[DocumentOut]
    total: int


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    document_ids: Optional[List[uuid.UUID]] = None
    top_k: Optional[int] = None


class SourceChunk(BaseModel):
    document_id: uuid.UUID
    filename: str
    chunk_index: int
    content: str
    score: float


class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[SourceChunk]
    llm_used: bool


class HealthOut(BaseModel):
    status: str
    database: str
    embedding_model: str
    llm_configured: bool
