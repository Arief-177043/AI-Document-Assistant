import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Document, Chunk
from app.schemas import DocumentOut, DocumentListOut
from app.services.rag import ingest_document
from app.utils.text_extraction import SUPPORTED_CONTENT_TYPES

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentOut, status_code=201)
async def upload_document(
    file: UploadFile = File(...), db: Session = Depends(get_db)
):
    raw_bytes = await file.read()
    size_mb = len(raw_bytes) / (1024 * 1024)
    if size_mb > settings.max_upload_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds max upload size of {settings.max_upload_mb}MB",
        )

    document = Document(
        id=uuid.uuid4(),
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(raw_bytes),
        status="processing",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # Synchronous ingestion keeps the demo simple and dependency-free.
    # For production, swap this for a background task / job queue.
    ingest_document(db, document, raw_bytes)
    db.refresh(document)

    chunk_count = db.scalar(
        select(func.count(Chunk.id)).where(Chunk.document_id == document.id)
    )
    result = DocumentOut.model_validate(document)
    result.chunk_count = chunk_count or 0
    return result


@router.get("", response_model=DocumentListOut)
def list_documents(db: Session = Depends(get_db)):
    documents = db.execute(select(Document).order_by(Document.created_at.desc())).scalars().all()
    out = []
    for doc in documents:
        chunk_count = db.scalar(
            select(func.count(Chunk.id)).where(Chunk.document_id == doc.id)
        )
        item = DocumentOut.model_validate(doc)
        item.chunk_count = chunk_count or 0
        out.append(item)
    return DocumentListOut(documents=out, total=len(out))


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    chunk_count = db.scalar(
        select(func.count(Chunk.id)).where(Chunk.document_id == document.id)
    )
    result = DocumentOut.model_validate(document)
    result.chunk_count = chunk_count or 0
    return result


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(document)
    db.commit()
    return None


@router.get("/meta/supported-types")
def supported_types():
    return {"supported_content_types": sorted(SUPPORTED_CONTENT_TYPES)}
