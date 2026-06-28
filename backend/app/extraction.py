import json
from typing import Dict, Any

from app.rag import call_llm

EXTRACTION_SYSTEM_PROMPT = (
    "You are a structured data extraction engine for private fund documents. "
    "Always respond with strict JSON only — no markdown, no commentary."
)

EXTRACTION_FIELDS_PROMPT_TEMPLATE = """Extract the following fields from the document text below.
If a field is not present, use null. Respond with ONLY this JSON shape:

{{
  "fund_name": string or null,
  "gp_name": string or null,
  "commitment_amount": number or null,
  "fee_percent": number or null,
  "capital_called_amount": number or null
}}

DOCUMENT TEXT:
{text}
"""


def extract_structured_fields(document_text: str) -> Dict[str, Any]:
    # Truncate to keep the prompt small/cheap. A production version would
    # extract per-chunk and merge results — fine to mention as a known
    # next step if asked about scaling this past a demo.
    truncated = document_text[:6000]
    prompt = EXTRACTION_FIELDS_PROMPT_TEMPLATE.format(text=truncated)
    raw = call_llm(prompt, system=EXTRACTION_SYSTEM_PROMPT)

    try:
        cleaned = raw.strip().strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
        parsed = json.loads(cleaned)
    except (json.JSONDecodeError, ValueError):
        parsed = {
            "fund_name": None,
            "gp_name": None,
            "commitment_amount": None,
            "fee_percent": None,
            "capital_called_amount": None,
        }

    parsed["_raw"] = raw
    return parsed
