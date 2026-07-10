import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import QueryLog
from app.schemas import QueryRequest, QueryResponse
from app.services.rag import answer_question

router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=QueryResponse)
def query_documents(payload: QueryRequest, db: Session = Depends(get_db)):
    answer, sources, llm_used = answer_question(
        db, payload.question, payload.document_ids, payload.top_k
    )

    db.add(
        QueryLog(
            id=uuid.uuid4(),
            question=payload.question,
            answer=answer,
            source_chunk_ids=None,
        )
    )
    db.commit()

    return QueryResponse(
        question=payload.question,
        answer=answer,
        sources=sources,
        llm_used=llm_used,
    )
