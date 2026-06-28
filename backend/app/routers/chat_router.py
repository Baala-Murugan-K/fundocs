from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, ChatMessage, User
from app.schemas import ChatQuery, ChatResponse
from app.auth import get_current_user
from app.rag import is_aggregation_query, answer_simple_query, answer_aggregation_query

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
def query(
    payload: ChatQuery, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    db.add(
        ChatMessage(
            user_id=current_user.id,
            document_id=payload.document_id,
            role="user",
            content=payload.query,
        )
    )
    db.commit()

    if payload.document_id is None and is_aggregation_query(payload.query):
        doc_ids = [d.id for d in db.query(Document).filter(Document.user_id == current_user.id).all()]
        result = answer_aggregation_query(payload.query, current_user.id, doc_ids)
    else:
        result = answer_simple_query(payload.query, current_user.id, payload.document_id)

    db.add(
        ChatMessage(
            user_id=current_user.id,
            document_id=payload.document_id,
            role="assistant",
            content=result["answer"],
        )
    )
    db.commit()

    return ChatResponse(answer=result["answer"], sources=result["sources"])
