# FundDocs AI — Frontend

React + Vite. Three pages, deliberately — don't add more under time pressure:

- **`/auth`** — login/signup toggle
- **`/documents`** — upload PDFs, list them, expand to view extracted structured fields
- **`/chat`** — ask questions, scoped to one document or "all documents" (the aggregation/agent path)

**Status: builds clean, verified.** `npm run build` produces a working
production bundle with no errors. I could not fully exercise it against
a live backend response from this sandbox (no access to Groq or
Hugging Face here) — test the full upload → fields → chat loop yourself
once both servers are running locally.

## Design notes (so you can explain it if asked)

One signature element, used consistently: every financial figure and
document reference renders as a small monospace "ledger chip"
(`.ledger-chip` in `index.css`) — a deliberate nod to the actual subject
(fund administration is about turning messy documents into clean,
auditable numbers). Ink-teal + paper + a muted gold accent instead of a
generic SaaS blue, restrained motion (a spinner, smooth scroll, nothing
more). If you get asked "why does it look like this" in an interview,
that's the honest answer — not "AI made it look nice."

## Setup

```bash
cd frontend
npm install
cp .env.example .env
```

By default `VITE_API_URL=http://localhost:8000` — point this at your
deployed Render URL once the backend is live.

```bash
npm run dev
```

Visit `http://localhost:5173`. Make sure the backend is running first
(`uvicorn app.main:app --reload` from the `backend/` folder) — the
frontend has nothing to talk to otherwise.

## Test sequence

1. Sign up with a test email/password
2. Upload a PDF on `/documents` — watch it appear in the list
3. Click "View fields" — confirm extracted fund name/fee/commitment show up (needs `GROQ_API_KEY` set on the backend)
4. Click "Ask about this" — confirm it jumps to `/chat` scoped to that doc
5. Ask a question — confirm an answer comes back with a `DOC-000x` source tag
6. Upload a second doc, switch scope to "All documents," ask something with "total" in it — confirms the aggregation path

If fields/chat return empty or a placeholder string, it's almost always
the backend's `GROQ_API_KEY` missing — not a frontend bug. Check there first.

## Deploying (Vercel)

1. Push to GitHub (can be the same repo as the backend, different folder)
2. Vercel → New Project → set root directory to `frontend`
3. Framework preset: Vite (auto-detected)
4. Add environment variable `VITE_API_URL` = your Render backend URL
5. Deploy

## Known limitations (mention these, don't hide them)

- Auth token lives in `localStorage` — fine for a demo, but no refresh-token
  rotation or expiry handling beyond what the backend's JWT already does.
- No loading skeletons, just spinners — acceptable for a project this size.
- No automated tests (Jest/RTL) — if asked, say this is the next thing
  you'd add, not that it doesn't matter.
