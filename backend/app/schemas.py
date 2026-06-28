from typing import Optional, List
from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DocumentOut(BaseModel):
    id: int
    filename: str
    doc_type: str
    char_count: int
    chunk_count: int

    class Config:
        from_attributes = True


class ExtractedFieldOut(BaseModel):
    fund_name: Optional[str] = None
    gp_name: Optional[str] = None
    commitment_amount: Optional[float] = None
    fee_percent: Optional[float] = None
    capital_called_amount: Optional[float] = None

    class Config:
        from_attributes = True


class ChatQuery(BaseModel):
    query: str
    document_id: Optional[int] = None  # None = search across all of the user's documents


class ChatResponse(BaseModel):
    answer: str
    sources: List[int]  # document ids actually used to answer
