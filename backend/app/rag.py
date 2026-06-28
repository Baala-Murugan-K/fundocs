from typing import List, Optional, Dict, Any

import requests

from app.config import settings
from app.document_processor import get_embedding_model, get_chroma_collection

AGGREGATION_KEYWORDS = ["total", "sum", "across all", "combined", "altogether", "overall"]


def is_aggregation_query(query: str) -> bool:
    q = query.lower()
    return any(kw in q for kw in AGGREGATION_KEYWORDS)


def retrieve_chunks(
    query: str, user_id: int, document_id: Optional[int] = None, top_k: int = 5
) -> List[Dict[str, Any]]:
    model = get_embedding_model()
    collection = get_chroma_collection()

    query_embedding = model.encode([query]).tolist()[0]

    where_filter: Dict[str, Any]
    if document_id is not None:
        where_filter = {"$and": [{"user_id": user_id}, {"document_id": document_id}]}
    else:
        where_filter = {"user_id": user_id}

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_filter,
    )

    chunks = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    for doc_text, meta in zip(docs, metas):
        chunks.append({"text": doc_text, "document_id": meta.get("document_id")})
    return chunks


def call_llm(prompt: str, system: str = "You are a precise financial document analyst.") -> str:
    if not settings.GROQ_API_KEY:
        return "[LLM not configured: set GROQ_API_KEY in .env to get real answers]"

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
    }
    response = requests.post(settings.GROQ_API_BASE, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def build_rag_prompt(query: str, chunks: List[Dict[str, Any]]) -> str:
    context_block = "\n\n---\n\n".join(
        f"[Source: Document {c['document_id']}]\n{c['text']}" for c in chunks
    )
    return (
        "Answer the question using ONLY the context below. "
        "If the answer isn't in the context, say so explicitly — do not guess.\n\n"
        f"CONTEXT:\n{context_block}\n\n"
        f"QUESTION: {query}\n\nANSWER:"
    )


def answer_simple_query(query: str, user_id: int, document_id: Optional[int]) -> Dict[str, Any]:
    chunks = retrieve_chunks(query, user_id, document_id, top_k=5)
    if not chunks:
        return {"answer": "No relevant content found. Upload a document first.", "sources": []}

    prompt = build_rag_prompt(query, chunks)
    answer = call_llm(prompt)
    sources = sorted(set(c["document_id"] for c in chunks))
    return {"answer": answer, "sources": sources}


def answer_aggregation_query(query: str, user_id: int, user_document_ids: List[int]) -> Dict[str, Any]:
    """
    Agent-style tool use: for a question like 'total capital called across
    all my funds', run a targeted sub-query PER document, extract a single
    number from each, then sum. This is routing + multiple tool calls +
    aggregation — not one LLM call pretending to be an agent.
    """
    per_doc_results = []
    running_total = 0.0
    used_sources = []

    for doc_id in user_document_ids:
        chunks = retrieve_chunks(query, user_id, document_id=doc_id, top_k=3)
        if not chunks:
            continue

        sub_prompt = (
            "From the context below, extract ONLY a numeric amount that "
            "DIRECTLY and SPECIFICALLY answers the question — the number must "
            "represent the exact concept being asked about (e.g. capital called, "
            "commitment amount), not any other figure that happens to appear in "
            "the text (e.g. a count of states, a page number, an unrelated "
            "percentage). If the context does not contain a number that "
            "specifically answers the question, respond with exactly 'NONE' — "
            "do not guess using a tangentially related number.\n\n"
            + build_rag_prompt(query, chunks)
        )
        raw = call_llm(
            sub_prompt,
            system="You extract a single number from text. Respond with only the number or NONE.",
        )
        cleaned = raw.strip().replace(",", "").replace("$", "")

        try:
            value = float(cleaned)
            running_total += value
            per_doc_results.append({"document_id": doc_id, "value": value})
            used_sources.append(doc_id)
        except ValueError:
            per_doc_results.append({"document_id": doc_id, "value": None, "raw": raw})

    summary_lines = [
        f"Document {r['document_id']}: {r['value'] if r['value'] is not None else 'not found'}"
        for r in per_doc_results
    ]
    answer = (
        f"Total across {len(used_sources)} document(s): {running_total:,.2f}\n\n"
        "Breakdown:\n" + "\n".join(summary_lines)
    )
    return {"answer": answer, "sources": used_sources}
