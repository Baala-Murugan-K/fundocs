# FundDocs AI

RAG-based document intelligence for private market fund documents (LPAs,
PPMs, capital call notices) — built to match the fund-administration
domain instead of being a generic "chat with your PDF" demo.

```
fundocs-ai/
├── backend/    FastAPI + SQLAlchemy + ChromaDB + Groq RAG pipeline
└── frontend/   React + Vite client
```

Each folder has its own README with full setup/deploy detail. This file
is just the order of operations to get the whole thing running.

## Run order

**1. Backend first — the frontend has nothing to talk to without it.**

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env — set GROQ_API_KEY (free key at console.groq.com)
uvicorn app.main:app --reload
```

Backend now runs at `http://localhost:8000`. Confirm it works at
`http://localhost:8000/docs` before touching the frontend at all.

**2. Frontend, in a second terminal:**

```bash
cd frontend
npm install
cp .env.example .env    # VITE_API_URL=http://localhost:8000 by default
npm run dev
```

Frontend runs at `http://localhost:5173`.

**3. Test the full loop:** sign up → upload a fund PDF → view extracted
fields → ask a question → ask a "total across all documents" question.

## Deploy order

1. Push this whole folder to one GitHub repo
2. Render: new Web Service, root directory `backend`, add env vars from `backend/.env`
3. Vercel: new project, root directory `frontend`, set `VITE_API_URL` to the Render URL
4. Re-test the full loop against the deployed URLs, not just localhost

## What's real vs. what's not (say this honestly in an interview)

Built and tested: JWT auth, PDF upload/chunking, the React UI, the API
contract between them. Written but not fully exercisable in a sandboxed
environment without external API access: the live RAG answers and
structured extraction — those need a real `GROQ_API_KEY` and your own
machine's internet access to Hugging Face for the embedding model. Test
that path yourself before you say "done."

Not built: automated tests. Don't claim them.
