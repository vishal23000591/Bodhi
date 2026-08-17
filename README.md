# Bodhi — AI Textbook Tutor in Your Mother Tongue

Bodhi converts a student's own textbook (PDF / photo / text) into a grounded, verified learning
loop: **Textbook → Grounded Knowledge → Teaching → Teach-back → Diagnosis → Verified Learning
State → Adaptive Practice → Mastery.**

Implemented as a modular-monolith FastAPI backend with five agent nodes (Knowledge Architect,
Pedagogical Tutor, Learning Diagnosis, Practice & Transfer, Mastery & Revision) orchestrated with
LangGraph, plus a React (Vite + Tailwind) frontend. See `Bodhi_Architecture_Design.md` and
`BODHI_5-Agent_Adaptive_Learning_Architecture.md` for the full design.

## Stack notes (vs. the original design doc)

The design doc specifies PaddleOCR and sentence-transformers. Both pull in heavy ML runtimes
(paddlepaddle, torch) that didn't fit this machine's available disk space, so this build uses
lighter, interface-equivalent substitutes:

- **OCR**: `pytesseract` (wraps the system `tesseract` binary) + PyMuPDF for digital PDF text,
  instead of PaddleOCR. Same role in the pipeline (`services/ocr_service.py`).
- **Embeddings**: ChromaDB's bundled default embedding function (`all-MiniLM-L6-v2` via
  ONNX Runtime) instead of a standalone `sentence-transformers` + torch install. Same model
  family, much smaller footprint.

Everything else (FastAPI, LangGraph, LangChain chunking, ChromaDB, MongoDB, NetworkX, OpenRouter)
matches the design doc as specified.

## Prerequisites

- Python 3.11 (not 3.14 — some deps don't ship 3.14 wheels yet)
- Node.js 18+
- `tesseract` on PATH (`brew install tesseract`) for image OCR
- A MongoDB instance reachable on port 27017 (Atlas or local)

## Backend setup

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8010
```

Config lives in `backend/.env` (already filled in with the provided MongoDB Atlas URI and
OpenRouter key/model). Key variables:

- `MONGODB_URI`, `MONGODB_DB_NAME`
- `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` (defaults to `nvidia/nemotron-3-ultra-550b-a55b:free`)
- `GROUNDING_THRESHOLD` — similarity cutoff below which the tutor refuses to answer (default 0.35)
- `MASTERY_THRESHOLD` — mastery score to consider a concept "done" (default 0.75)
- `CORS_ORIGINS` — must include the frontend's origin (default `http://localhost:5183`)

> **Note on MongoDB Atlas + sandboxed dev environments:** Atlas connects over port 27017, which
> some sandboxed/proxied networks (this one included) block while still allowing HTTPS (443).
> If `uvicorn` hangs on startup or `pymongo` times out, that's almost always this — not a bad
> URI. It will connect normally from an unrestricted network. For local iteration this repo was
> verified against a local `mongod` by overriding the env var:
> `MONGODB_URI="mongodb://127.0.0.1:27017" uvicorn app.main:app --port 8010`.

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Runs on `http://localhost:5183` (fixed port — see `vite.config.js`). Points at the backend via
`VITE_API_BASE_URL` in `frontend/.env` (defaults to `http://localhost:8010`).

## Verified end-to-end

Backend routes were exercised directly against the real OpenRouter model and a live MongoDB:
document upload → OCR/chunk/embed → LLM concept extraction → NetworkX knowledge graph →
topologically-ordered learning path → grounded tutor explanation (Tamil) → grounding guardrail
refusal on an out-of-scope question → teach-back → misconception diagnosis (correctly caught
"oxygen is an input") → misconception-aware MCQ distractors → answer scoring → mastery
recommendation. The frontend was smoke-tested end-to-end in a real headless-Chromium browser
session through the same flow.

One practical note: the free-tier Nemotron model can take 30-90s for longer generations
(concept extraction batches, 5-MCQ+2-SA practice sets). The frontend's API client is configured
with a 120s timeout to accommodate this — expect a genuine wait on the Processing and Practice
screens, not a bug.

## Project layout

```
backend/app/
├── main.py                     FastAPI app + CORS + router wiring
├── config.py                   pydantic-settings from .env
├── db.py                       MongoDB collections
├── orchestrator/                LangGraph build + compile (ingestion graph + tutoring graph)
├── graph/                       shared state schema, node functions, deterministic edge routers
├── agents/                      the 5 agents (knowledge, tutor, diagnosis, practice, mastery)
├── rag/                         chunking, ChromaDB vector store, grounded retrieval
├── knowledge/                   NetworkX knowledge graph + evidence store
├── state/                       student learning state persistence
├── services/                    OCR, document ingestion, OpenRouter LLM wrapper
├── routes/                      documents, tutor, teachback, practice, mastery
└── prompts/                     system prompts per agent

frontend/src/
├── pages/                       Home → Processing → Textbook → Learn → TeachBack → Practice → Mastery
├── components/                  UploadBox, TopicCard, TutorMessage, EvidenceCard, TeachBackBox,
│                                 DiagnosisCard, QuizQuestion, MasteryChart, Layout
├── context/SessionContext.jsx   dummy session id + document/concept/language state
└── services/api.js              Axios wrapper for the backend routes
```
# Bodhi
