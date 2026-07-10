import uuid
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Chunk, Document
from app.schemas import SourceChunk
from app.services.embeddings import embed_query, embed_texts
from app.services.llm import generate_answer, is_llm_configured
from app.utils.chunking import chunk_text
from app.utils.text_extraction import extract_text


def ingest_document(db: Session, document: Document, raw_bytes: bytes) -> None:
    """Extract text, chunk it, embed it, and persist chunks for a document."""
    try:
        text = extract_text(document.filename, document.content_type, raw_bytes)
        pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap)

        if not pieces:
            document.status = "failed"
            document.error_message = "No extractable text found in document."
            db.commit()
            return

        vectors = embed_texts(pieces)

        for idx, (piece, vector) in enumerate(zip(pieces, vectors)):
            db.add(
                Chunk(
                    id=uuid.uuid4(),
                    document_id=document.id,
                    chunk_index=idx,
                    content=piece,
                    embedding=vector,
                )
            )

        document.status = "ready"
        document.error_message = None
        db.commit()

    except Exception as exc:  # noqa: BLE001
        document.status = "failed"
        document.error_message = str(exc)[:1000]
        db.commit()


def retrieve_relevant_chunks(
    db: Session,
    question: str,
    document_ids: Optional[List[uuid.UUID]] = None,
    top_k: Optional[int] = None,
) -> List[SourceChunk]:
    k = top_k or settings.top_k
    query_vector = embed_query(question)

    stmt = select(Chunk, Document).join(Document, Chunk.document_id == Document.id)
    if document_ids:
        stmt = stmt.where(Chunk.document_id.in_(document_ids))

    stmt = stmt.order_by(Chunk.embedding.cosine_distance(query_vector)).limit(k)
    results = db.execute(stmt).all()

    # Compute a human-readable cosine similarity score per retrieved row.
    scored = []
    for chunk, doc in results:
        import numpy as np

        v1 = np.array(chunk.embedding)
        v2 = np.array(query_vector)
        cos_sim = float(np.dot(v1, v2) / ((np.linalg.norm(v1) * np.linalg.norm(v2)) + 1e-8))
        scored.append(
            SourceChunk(
                document_id=doc.id,
                filename=doc.filename,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                score=round(cos_sim, 4),
            )
        )

    return scored


def answer_question(
    db: Session,
    question: str,
    document_ids: Optional[List[uuid.UUID]] = None,
    top_k: Optional[int] = None,
):
    sources = retrieve_relevant_chunks(db, question, document_ids, top_k)
    context_chunks = [s.content for s in sources]
    answer = generate_answer(question, context_chunks)
    return answer, sources, is_llm_configured()
