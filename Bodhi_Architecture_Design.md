# Bodhi — Architecture Design Document
### 5-Agent Adaptive Learning Architecture, Implemented
### PS-S01: AI Textbook Tutor in Your Mother Tongue

---

## 1. System Overview

Bodhi converts a student's own textbook (photo/PDF/text) into a grounded, verified learning loop:

```
Textbook → Grounded Knowledge → Teaching → Teach-back → Diagnosis
    → Verified Learning State → Adaptive Practice → Mastery
```

This is implemented as a **modular monolith** (single FastAPI backend, single React frontend) with **five agent nodes orchestrated through an explicit LangGraph state machine**, not five independent chatbots.

| Layer | Technology |
|---|---|
| Backend framework | FastAPI (Python 3.11+) |
| OCR | PaddleOCR (photos) + PyMuPDF (digital PDFs) |
| Chunking / RAG utilities | LangChain |
| Vector store | ChromaDB |
| Primary database | MongoDB |
| Knowledge graph | NetworkX (persisted as JSON in MongoDB) |
| Agent orchestration | LangGraph |
| LLM | OpenRouter (Nvidia Nemotron) primary, Claude/Gemini fallback, Groq demo-day backup |
| Frontend | React (Vite) + Tailwind CSS |
| Auth | None (dummy session ID) |

---

## 2. High-Level Component Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                            FRONTEND                                │
│              React (Vite) + Tailwind + Axios                      │
│  Home → Processing → Textbook → Learn → TeachBack → Practice →    │
│  Mastery                                                           │
└───────────────────────────────┬────────────────────────────────────┘
                                 │ REST (JSON)
┌───────────────────────────────▼────────────────────────────────────┐
│                         FASTAPI BACKEND                             │
│                                                                      │
│  routes/  →  orchestrator/  →  LangGraph State Machine             │
│                                                                      │
│   ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │
│   │ Knowledge  │→ │   Tutor    │→ │ Diagnosis  │→ │  Practice  │  │
│   │   Node     │  │   Node     │  │   Node     │  │   Node     │  │
│   └────────────┘  └────────────┘  └────────────┘  └────────────┘  │
│                              │                                      │
│                        ┌─────▼──────┐                               │
│                        │  Mastery   │                               │
│                        │    Node    │                               │
│                        └────────────┘                               │
│                                                                      │
│   services/           state/                knowledge/              │
│   ocr_service.py      student_state.py       graph.py (NetworkX)   │
│   document_service.py                        evidence.py            │
│   llm_service.py                                                    │
└───────┬───────────────────┬───────────────────────┬─────────────────┘
        │                   │                       │
        ▼                   ▼                       ▼
  ┌───────────┐      ┌────────────┐          ┌─────────────┐
  │ ChromaDB  │      │  MongoDB   │          │ LLM Provider │
  │ (vectors) │◄────►│ (state,    │          │ OpenRouter/  │
  │           │chunk_id  chunks,  │          │ Claude/Gemini│
  └───────────┘      │  graph)    │          │ /Groq        │
                      └────────────┘          └─────────────┘
```

---

## 3. Backend Folder Structure

```
backend/app/
├── main.py
│
├── orchestrator/
│   └── learning_orchestrator.py      # LangGraph build + compile
│
├── graph/
│   ├── state_schema.py               # Pydantic: StudentLearningState
│   ├── nodes.py                      # node functions (wrap agents)
│   └── edges.py                      # conditional routing functions
│
├── agents/
│   ├── knowledge_agent.py
│   ├── tutor_agent.py
│   ├── diagnosis_agent.py
│   ├── practice_agent.py
│   └── mastery_agent.py
│
├── rag/
│   ├── chunking.py                   # LangChain text splitter
│   ├── embeddings.py                 # sentence-transformers wrapper
│   ├── vector_store.py               # ChromaDB client wrapper
│   └── retrieval.py                  # similarity search + Mongo hydration
│
├── knowledge/
│   ├── graph.py                      # NetworkX build/query/serialize
│   └── evidence.py                   # evidence linking helpers
│
├── state/
│   └── student_state.py              # Mongo read/write for learning state
│
├── services/
│   ├── ocr_service.py                # PaddleOCR + PyMuPDF dispatch
│   ├── document_service.py           # upload handling, normalization
│   └── llm_service.py                # provider-agnostic LLM wrapper
│
├── routes/
│   ├── documents.py                  # POST /documents/upload
│   ├── tutor.py                      # POST /tutor/explain
│   ├── teachback.py                  # POST /teachback/evaluate
│   ├── practice.py                   # POST /practice/generate, /practice/answer
│   └── mastery.py                    # GET /mastery/{student_id}
│
├── prompts/
│   ├── tutor_prompts.py
│   ├── diagnosis_prompts.py
│   └── practice_prompts.py
│
└── requirements.txt
```

---

## 4. Agent Orchestration — LangGraph Design

### 4.1 Shared State Schema

```python
class StudentLearningState(BaseModel):
    student_id: str
    document_id: str
    current_concept: str
    mastery: float                    # 0.0 - 1.0
    misconceptions: list[dict]        # [{concept, belief, confidence}]
    weak_concepts: list[str]
    difficulty: str                   # "easy" | "medium" | "hard"
    last_teach_back: str | None
    next_action: str                  # "RETEACH" | "PRACTICE" | "NEXT_CONCEPT"
    history: list[dict]
```

This single object is passed through every LangGraph node and updated in place — it is also what gets persisted to MongoDB after each turn.

### 4.2 Graph Structure

```
        ┌──────────────┐
        │  knowledge   │  (runs once per upload, not per turn)
        │    _node     │
        └──────┬───────┘
               ▼
        ┌──────────────┐
        │    tutor     │◄─────────────┐
        │    _node     │               │
        └──────┬───────┘               │
               ▼                       │ RETEACH
        ┌──────────────┐               │ (different strategy)
        │  diagnosis   │───────────────┘
        │    _node     │
        └──────┬───────┘
               ▼
        [ mastery >= threshold? ]
          │                │
     NO   │                │  YES
          ▼                ▼
   ┌──────────────┐  ┌──────────────┐
   │   practice   │  │   mastery    │
   │    _node     │  │    _node     │
   └──────┬───────┘  └──────────────┘
          ▼
   [ transfer task passed? ]
     │              │
 NO  │              │ YES
     ▼              ▼
  diagnosis_node   mastery_node
```

### 4.3 Conditional Edge Logic (deterministic, not LLM-decided)

```python
def route_after_diagnosis(state: StudentLearningState) -> str:
    if state.misconceptions:
        return "tutor_node"       # reteach with new strategy
    if state.mastery >= 0.75:
        return "mastery_node"
    return "practice_node"

def route_after_practice(state: StudentLearningState) -> str:
    if state.next_action == "RETEACH":
        return "diagnosis_node"
    return "mastery_node"
```

This is the mechanism that satisfies the doc's requirement: *"The system is responding to changing student state — that is the core agentic behavior"* — while staying fully deterministic and explainable to judges.

---

## 5. Data Pipeline

### 5.1 Ingestion

```
Upload (PDF/Image/Text)
      │
      ▼
document_service.py → detect input type
      │
   ┌──┴───┐
   ▼      ▼
 PDF    Image
   │      │
PyMuPDF  PaddleOCR
   │      │
   └──┬───┘
      ▼
 Normalized text + page metadata
      ▼
 LangChain RecursiveCharacterTextSplitter
      ▼
 Chunks: {chunk_id, page, section, text, document_id}
      ▼
   ┌──────────────┴──────────────┐
   ▼                             ▼
sentence-transformers        MongoDB
  → embedding                (store chunk text + metadata)
   ▼
ChromaDB.add(chunk_id, embedding, metadata)
```

### 5.2 Retrieval (per student question / tutor turn)

```
Student question
      ▼
Embed question (sentence-transformers)
      ▼
ChromaDB similarity_search(top_k=5, filter={document_id})
      ▼
Returned chunk_ids
      ▼
Fetch full chunk text + page numbers from MongoDB
      ▼
Grounding context passed to tutor_node → llm_service.py
```

### 5.3 Knowledge Graph Construction (one-time, per upload)

```
Chunks → knowledge_agent.py (LLM call: extract concepts + relationships)
      ▼
JSON: {concept, prerequisites[], dependents[], related[], evidence_chunk_id}
      ▼
NetworkX graph built in memory
      ▼
Serialized (node_link_data) → stored as a MongoDB document keyed by document_id
```

---

## 6. MongoDB Collections

```javascript
// chunks
{
  chunk_id: "chunk_001",
  document_id: "book_001",
  page: 12,
  section: "Photosynthesis",
  text: "..."
}

// student_state
{
  student_id: "student_001",
  document_id: "book_001",
  current_concept: "photosynthesis",
  mastery: 0.62,
  misconceptions: [
    { concept: "oxygen", belief: "oxygen is an input", confidence: 0.87 }
  ],
  weak_concepts: ["glucose", "application"],
  difficulty: "medium",
  next_action: "RETEACH",
  history: [ /* turn-by-turn log */ ]
}

// knowledge_graph
{
  document_id: "book_001",
  graph_json: { /* NetworkX node_link_data */ }
}
```

**ChromaDB collection:** one collection per `document_id`, metadata on each vector = `{chunk_id, page, section}`.

---

## 7. LLM Service Design

```python
# services/llm_service.py

def generate(prompt: str, agent_type: str, response_schema: BaseModel = None):
    provider = PROVIDER_MAP.get(agent_type, "nemotron")   # e.g. tutor -> claude
    try:
        return call_provider(provider, prompt, response_schema)
    except (RateLimitError, ProviderError):
        return call_provider(FALLBACK_MAP[provider], prompt, response_schema)
```

| Agent | Primary provider | Fallback |
|---|---|---|
| Tutor (Tamil teaching) | Claude / Gemini | OpenRouter Nemotron |
| Diagnosis | OpenRouter Nemotron | Claude / Gemini |
| Practice | OpenRouter Nemotron | Claude / Gemini |
| Knowledge Architect | Either | Groq (demo backup) |

Structured JSON outputs (misconception objects, MCQ objects, mastery updates) are enforced via LangChain's `PydanticOutputParser` against the schemas in `graph/state_schema.py`.

---

## 8. API Surface

| Endpoint | Method | Purpose |
|---|---|---|
| `/documents/upload` | POST | ingest PDF/image/text → OCR → chunk → embed → store |
| `/tutor/explain` | POST | run tutor_node for current concept, return Tamil explanation + evidence |
| `/teachback/evaluate` | POST | run diagnosis_node on student's free-text explanation |
| `/practice/generate` | POST | run practice_node → 5 MCQs + 2 short answers |
| `/practice/answer` | POST | score answer, explain wrong options, update state |
| `/mastery/{student_id}` | GET | current mastery, weak concepts, next recommended concept |

Every route calls into the LangGraph orchestrator rather than agents directly — the orchestrator owns state transitions.

---

## 9. Frontend Structure

```
frontend/src/
├── pages/
│   Home.jsx → Processing.jsx → Textbook.jsx → Learn.jsx →
│   TeachBack.jsx → Practice.jsx → Mastery.jsx
├── components/
│   UploadBox, TopicCard, TutorMessage, EvidenceCard,
│   TeachBackBox, DiagnosisCard, QuizQuestion, MasteryChart
├── services/api.js       # Axios wrapper for all backend routes
├── App.jsx
└── index.css              # Tailwind
```

Each page maps 1:1 to a stage in the core learning loop, so the frontend flow visually mirrors the LangGraph state machine — useful to point out to judges directly.

---

## 10. Grounding Guardrail (judged at 25%)

Enforced at the retrieval layer, not just the prompt:

1. ChromaDB similarity search returns a **similarity score** per chunk.
2. If the top score falls below a threshold (e.g. `< 0.4`), the retrieval layer returns **no context**.
3. `tutor_node` receives an explicit `grounded: false` flag and responds with a fixed refusal template ("this isn't covered in the uploaded chapter") **instead of calling the LLM with no context** — this removes the hallucination risk at the system level rather than trusting the LLM to self-police.

```python
def retrieve(question, document_id):
    results = chroma_client.query(question, filter={"document_id": document_id})
    if not results or results[0].score < GROUNDING_THRESHOLD:
        return {"grounded": False, "chunks": []}
    return {"grounded": True, "chunks": hydrate_from_mongo(results)}
```

---

## 11. Deployment (demo-day)

| Layer | Option |
|---|---|
| Backend | Local (Uvicorn) preferred for demo reliability; Render/Railway as backup |
| Frontend | Local (Vite dev server) or Vercel |
| MongoDB | Local instance or MongoDB Atlas free tier |
| ChromaDB | Local persistent client (no separate server needed) |

---

## 12. Build Order (mirrors the doc's mandatory-core-first rule)

1. Upload → OCR (PaddleOCR/PyMuPDF) → chunk → embed → ChromaDB + MongoDB
2. Retrieval + grounding guardrail
3. Tutor node — Tamil explanation from grounded context
4. Teach-back → Diagnosis node (misconception JSON output)
5. LangGraph wiring: tutor → diagnosis → conditional routing
6. Practice node — 5 MCQs + 2 short answers, wrong-answer explanations
7. Mastery node — next-concept recommendation
8. Frontend wiring end-to-end
9. Knowledge graph (NetworkX) — differentiation layer, only after step 1–8 work live
10. UI polish + demo rehearsal

Do not start step 9 until steps 1–8 run end-to-end live, per the architecture doc's explicit warning against scope creep.
