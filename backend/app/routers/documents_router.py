import os
import shutil
import tempfile
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, ExtractedField, User
from app.schemas import DocumentOut, ExtractedFieldOut
from app.auth import get_current_user
from app.document_processor import extract_text_from_pdf, chunk_text, embed_and_store_chunks
from app.extraction import extract_structured_fields

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentOut)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = tmp.name

    try:
        text = extract_text_from_pdf(tmp_path)
    finally:
        os.unlink(tmp_path)

    if not text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found (is this a scanned PDF?)")

    document = Document(user_id=current_user.id, filename=file.filename, char_count=len(text))
    db.add(document)
    db.commit()
    db.refresh(document)

    chunks = chunk_text(text)
    chunk_count = embed_and_store_chunks(document.id, current_user.id, chunks)
    document.chunk_count = chunk_count
    db.commit()

    # Structured extraction is a separate concern from chat — runs once on upload
    fields = extract_structured_fields(text)
    extracted = ExtractedField(
        document_id=document.id,
        fund_name=fields.get("fund_name"),
        gp_name=fields.get("gp_name"),
        commitment_amount=fields.get("commitment_amount"),
        fee_percent=fields.get("fee_percent"),
        capital_called_amount=fields.get("capital_called_amount"),
        raw_extraction_json=str(fields.get("_raw")),
    )
    db.add(extracted)
    db.commit()
    db.refresh(document)
    return document


@router.get("", response_model=List[DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Document).filter(Document.user_id == current_user.id).all()


@router.get("/{document_id}/fields", response_model=ExtractedFieldOut)
def get_fields(
    document_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    doc = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    fields = db.query(ExtractedField).filter(ExtractedField.document_id == document_id).first()
    if not fields:
        raise HTTPException(status_code=404, detail="No extracted fields for this document yet")
    return fields
