from typing import List, Optional

import strawberry
from fastapi import Depends, Request
from strawberry.fastapi import GraphQLRouter
from strawberry.types import Info
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document as DocumentModel, ExtractedField as ExtractedFieldModel
from app.auth import get_user_from_token
from app.rag import is_aggregation_query, answer_simple_query, answer_aggregation_query


async def get_context(request: Request, db: Session = Depends(get_db)):
    """
    Reuses the same get_db dependency the REST routes use (proper session
    cleanup via FastAPI's Depends), and pulls the user off the same
    Authorization header REST expects — one auth system, two transports.
    """
    user = None
    auth_header = request.headers.get("authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        token = auth_header.split(" ", 1)[1]
        try:
            user = get_user_from_token(token, db)
        except Exception:
            user = None
    return {"db": db, "user": user}


def require_user(info: Info):
    user = info.context.get("user")
    if user is None:
        raise Exception("Not authenticated — pass a Bearer token in the Authorization header")
    return user


@strawberry.type
class ExtractedFieldsType:
    fund_name: Optional[str]
    gp_name: Optional[str]
    commitment_amount: Optional[float]
    fee_percent: Optional[float]
    capital_called_amount: Optional[float]


@strawberry.type
class DocumentType:
    id: int
    filename: str
    doc_type: str
    char_count: int
    chunk_count: int


@strawberry.type
class ChatResultType:
    answer: str
    sources: List[int]


@strawberry.type
class Query:
    @strawberry.field(description="List the authenticated user's uploaded documents.")
    def documents(self, info: Info) -> List[DocumentType]:
        user = require_user(info)
        db = info.context["db"]
        docs = db.query(DocumentModel).filter(DocumentModel.user_id == user.id).all()
        return [
            DocumentType(
                id=d.id,
                filename=d.filename,
                doc_type=d.doc_type,
                char_count=d.char_count,
                chunk_count=d.chunk_count,
            )
            for d in docs
        ]

    @strawberry.field(description="Get the LLM-extracted structured fields for one document.")
    def document_fields(self, info: Info, document_id: int) -> Optional[ExtractedFieldsType]:
        user = require_user(info)
        db = info.context["db"]

        doc = (
            db.query(DocumentModel)
            .filter(DocumentModel.id == document_id, DocumentModel.user_id == user.id)
            .first()
        )
        if not doc:
            return None

        fields = (
            db.query(ExtractedFieldModel)
            .filter(ExtractedFieldModel.document_id == document_id)
            .first()
        )
        if not fields:
            return None

        return ExtractedFieldsType(
            fund_name=fields.fund_name,
            gp_name=fields.gp_name,
            commitment_amount=fields.commitment_amount,
            fee_percent=fields.fee_percent,
            capital_called_amount=fields.capital_called_amount,
        )


@strawberry.type
class Mutation:
    @strawberry.mutation(
        description="Ask a question. Omit documentId to search across all of the "
        "user's documents — aggregation-style questions (containing 'total', "
        "'sum', etc.) trigger the per-document agent path instead of plain RAG."
    )
    def chat_query(self, info: Info, query: str, document_id: Optional[int] = None) -> ChatResultType:
        user = require_user(info)
        db = info.context["db"]

        if document_id is None and is_aggregation_query(query):
            doc_ids = [
                d.id for d in db.query(DocumentModel).filter(DocumentModel.user_id == user.id).all()
            ]
            result = answer_aggregation_query(query, user.id, doc_ids)
        else:
            result = answer_simple_query(query, user.id, document_id)

        return ChatResultType(answer=result["answer"], sources=result["sources"])


schema = strawberry.Schema(query=Query, mutation=Mutation)

graphql_router = GraphQLRouter(schema, context_getter=get_context)
