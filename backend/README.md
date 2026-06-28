# FundDocs AI — Backend

RAG-based document intelligence for private market fund documents (LPAs,
PPMs, capital call notices). Built to match Juniper Square's actual domain
— fund administration — instead of being a generic "chat with your PDF" demo.

**Status: this backend has been tested and works.** Auth (signup/login,
duplicate-email rejection, wrong-password rejection, protected routes) and
PDF text extraction + chunking are verified end-to-end. The RAG query and
structured-extraction paths are written and degrade gracefully with no
crash if no LLM key is set — but they need a live `GROQ_API_KEY` and an
internet connection (to download the embedding model from Hugging Face
the first time) to actually answer questions. **Test that part on your own
machine before you call this "done."**

---

## What's actually built

| Feature | File | JD bullet it maps to |
|---|---|---|
| Signup/login, JWT auth | `auth.py`, `routers/auth_router.py` | general backend, security basics |
| PDF upload → text → chunks | `document_processor.py` | "data manipulation," "RESTful APIs" |
| Embeddings + vector storage (Chroma) | `document_processor.py` | "vector databases" |
| RAG question-answering | `rag.py`, `routers/chat_router.py` | "LLMs," "RAG," "AI-powered features" |
| Multi-document aggregation (agent pattern) | `rag.py: answer_aggregation_query` | "AI agents" |
| Structured field extraction → SQL | `extraction.py`, `models.py` | "databases," "data processing" |
| GraphQL queries + mutation alongside REST | `graphql_schema.py` | "GraphQL services" |

## What's deliberately NOT built (don't add these under time pressure)

- No multi-user roles/permissions
- No fancy UI animations (frontend isn't in this pass — see "Next steps")
- No fine-tuned or custom embedding models
- Chunking is a simple sliding character window, not sentence/paragraph-aware — this is a known, citable limitation, not a hidden bug

---

## Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:
- `JWT_SECRET` — any long random string
- `GROQ_API_KEY` — get a free key at https://console.groq.com (this is the
  one thing you cannot skip — without it, chat/extraction return a
  placeholder string instead of real answers)

First run will download the `all-MiniLM-L6-v2` embedding model
(~80MB) from Hugging Face — needs internet, only happens once.

```bash
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` — FastAPI auto-generates an interactive
Swagger UI for every endpoint. Use this to test without building the
frontend first.

---

## Manual test sequence (do this before touching the frontend)

1. `POST /auth/signup` — `{"email": "you@test.com", "password": "test1234"}` → copy the `access_token`
2. Click "Authorize" in `/docs`, paste the token
3. `POST /documents/upload` — upload a real LPA/PPM/capital call PDF (search "sample LPA pdf" or "sample capital call notice pdf" — several law firms and fund admins publish templates publicly)
4. `GET /documents/{id}/fields` — confirm fund name / commitment / fee got extracted
5. `POST /chat/query` — `{"query": "What is the management fee?", "document_id": <id>}`
6. Upload a second document, then `POST /chat/query` with no `document_id` and a query containing "total" — confirms the multi-document aggregation path fires
7. Open `http://localhost:8000/graphql` in a browser — GraphiQL loads. Set an HTTP header `Authorization: Bearer <token>` (there's a "Headers" tab at the bottom), then run:
   ```graphql
   { documents { id filename chunkCount } }
   ```
   and
   ```graphql
   mutation { chatQuery(query: "What is the management fee?") { answer sources } }
   ```
   Same auth, same underlying logic as the REST endpoints — this exists specifically because the JD lists GraphQL alongside REST.

If step 5 or 6 returns the `[LLM not configured...]` placeholder, your
`GROQ_API_KEY` isn't being picked up — check `.env` is in the `backend/`
folder, not the repo root.

---

## Known issue already fixed for you

`passlib==1.7.4` breaks with `bcrypt>=4.1` — you'll get a confusing
`"password cannot be longer than 72 bytes"` error even on an 8-character
password. This is a known compatibility bug, not your code. `bcrypt==4.0.1`
is already pinned in `requirements.txt` — **do not upgrade it** without
retesting signup/login.

---

## Deploying (Render)

1. Push this repo to GitHub
2. New Web Service on Render → connect repo, root directory `backend`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add the same env vars from `.env` in Render's dashboard
6. **Render's free tier has an ephemeral filesystem** — your SQLite DB and
   Chroma vector store will reset on every redeploy/restart. For a demo
   this is acceptable (re-upload after a restart), but say this out loud
   in the interview as a known limitation, not something to hide.
7. If you want persistence without paying: swap `DATABASE_URL` to a free
   Supabase Postgres instance (one line change, no code change) — Chroma
   data will still reset on Render's free tier regardless.

---

## If asked to defend design choices in an interview

- **Why chunking by characters and not sentences?** Faster to implement
  under time pressure; sentence-aware chunking (e.g. via `nltk` or
  paragraph splitting) preserves more semantic coherence per chunk and
  is the documented next step.
- **Why SQLite by default?** Zero setup cost for local dev and grading;
  swapping to Postgres is a one-line env var change because everything
  goes through SQLAlchemy — no code changes needed.
- **Why is the aggregation query an "agent" and not just one more RAG call?**
  It routes to a different code path, makes one retrieval + LLM call
  *per document* rather than one shared call, and aggregates the
  per-document numeric outputs afterward — that's tool-use/orchestration,
  not a single prompt.
- **Why JWT and not session cookies?** Stateless auth, no server-side
  session store needed, fine for an API consumed by a separate React frontend.
- **Biggest known weakness?** No retry/error handling around the Groq API
  call — a timeout or rate limit currently bubbles up as a 500. Worth
  mentioning unprompted; it shows you know where the gaps are.
- **Why REST AND GraphQL, not just one?** The JD lists both. REST covers
  the upload/chat flows the frontend actually uses; GraphQL exposes the
  same read queries (`documents`, `documentFields`) and the chat mutation
  through one schema instead of duplicating endpoints per use case —
  same auth, same underlying resolvers, different transport. It's a thin
  layer on purpose: depth in REST, breadth-of-exposure in GraphQL, not
  two competing implementations of the same logic.

---

## Next steps (not done yet)

- React frontend: login/signup pages, document upload, chat UI, fields table view
- Basic retry/backoff around the Groq call
- Swap SQLite → Supabase Postgres before final deploy if you want persistence
