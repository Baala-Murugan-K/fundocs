from typing import List

import os
import pdfplumber

os.environ["ANONYMIZED_TELEMETRY"] = "False"
# Heavy ML objects are lazy-loaded so importing this module never triggers
# a model download — only calling embed_and_store_chunks() does.
_embedding_model = None
_chroma_client = None
_collection = None


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        from app.config import settings
        _embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _embedding_model


def get_chroma_collection():
    global _chroma_client, _collection
    if _collection is None:
        import chromadb
        from app.config import settings
        _chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
        _collection = _chroma_client.get_or_create_collection("fund_documents")
    return _collection


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
    return "\n".join(text_parts)


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    """
    Sliding-window character chunker with overlap.
    Deliberately simple for the demo — word/sentence-aware chunking
    (e.g. splitting on paragraph boundaries) is a known improvement to
    mention if asked about limitations in an interview.
    """
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        next_start = end - overlap
        if next_start <= start:  # safety net against an infinite loop
            break
        start = next_start
    return chunks


def embed_and_store_chunks(document_id: int, user_id: int, chunks: List[str]) -> int:
    if not chunks:
        return 0

    model = get_embedding_model()
    collection = get_chroma_collection()

    embeddings = model.encode(chunks).tolist()
    ids = [f"doc{document_id}_chunk{i}" for i in range(len(chunks))]
    metadatas = [
        {"document_id": document_id, "user_id": user_id, "chunk_index": i}
        for i in range(len(chunks))
    ]

    collection.add(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
    return len(chunks)
