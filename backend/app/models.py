from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    documents = relationship("Document", back_populates="owner")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    doc_type = Column(String, default="unspecified")  # LPA, PPM, capital_call_notice
    char_count = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="documents")
    fields = relationship("ExtractedField", back_populates="document", uselist=False)


class ExtractedField(Base):
    """
    Structured data pulled out of an unstructured document by the LLM.
    Kept as its own table, separate from chat — this is the part of the
    project that maps most directly to what a fund administration platform
    actually needs (clean structured records), not the chatbot itself.
    """
    __tablename__ = "extracted_fields"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, unique=True)
    fund_name = Column(String, nullable=True)
    gp_name = Column(String, nullable=True)
    commitment_amount = Column(Float, nullable=True)
    fee_percent = Column(Float, nullable=True)
    capital_called_amount = Column(Float, nullable=True)
    raw_extraction_json = Column(Text, nullable=True)  # audit trail of the raw LLM output

    document = relationship("Document", back_populates="fields")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)  # null = cross-document query
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
