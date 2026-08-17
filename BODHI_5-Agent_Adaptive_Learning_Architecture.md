![alt text](image.png)# BODHI — 5-Agent Adaptive Learning Architecture

## AI Textbook Tutor in Your Mother Tongue

> **Core principle:**  
> **Don't optimize for answering the student's question. Optimize for increasing the student's verified mastery.**

---

# 1. Executive Summary

Bodhi is an AI-powered textbook tutor designed around the PS-S01 problem statement: **AI Textbook Tutor in Your Mother Tongue**.

The student provides their own textbook content through a PDF, photographed page, image, or text. Bodhi converts that material into a grounded learning environment, teaches the content in a regional language, answers textbook-grounded questions, asks the student to explain concepts back in their own words, identifies specific misconceptions, and generates adaptive practice.

The system is designed as a **five-agent learning architecture**:

1. **Knowledge Architect Agent** — converts textbook material into structured, evidence-backed knowledge.
2. **Pedagogical Tutor Agent** — decides how the concept should be taught.
3. **Learning Diagnosis Agent** — determines what the student actually understands and identifies misconceptions.
4. **Practice & Transfer Agent** — generates learning evidence through recall, explanation, application, transfer, and teach-back tasks.
5. **Mastery & Revision Agent** — determines what the student should learn next and, where implemented, when weak concepts should be revisited.

The agents are **not independent chatbots**. They operate over a shared **Student Learning State**, coordinated by a central **Bodhi Learning Orchestrator**.

---

# 2. Problem Statement Alignment

PS-S01 requires Bodhi to:

- ingest a textbook page through photo/PDF/text;
- perform OCR or equivalent extraction;
- ground answers using the uploaded material;
- teach in one regional language with high quality;
- use simple, local analogies;
- perform a teach-back loop;
- evaluate free-text student responses;
- identify specific misconceptions;
- generate 5 MCQs and 2 short-answer questions;
- adapt practice difficulty based on performance;
- explain wrong answers;
- support live grounding tests involving both in-scope and out-of-scope questions.

The problem statement also identifies voice mode, weak-topic memory/revision scheduling, and diagram explanation as stretch goals.

Therefore, Bodhi's architecture is deliberately centered on:

```text
Textbook
   ↓
Grounded Knowledge
   ↓
Teaching
   ↓
Teach-back
   ↓
Diagnosis
   ↓
Verified Learning State
   ↓
Adaptive Practice
   ↓
Mastery
```

The five-agent architecture must strengthen this loop rather than become a separate generic multi-agent platform.

---

# 3. Product Vision

## 3.1 What Bodhi is

Bodhi is a **personalized AI tutor built around the student's own textbook**.

The key difference from a generic chatbot is that Bodhi does not optimize for producing the best possible answer.

Instead, it asks:

- What does the textbook actually say?
- What does this student currently understand?
- What misconception is preventing progress?
- How should this concept be taught differently?
- What evidence would demonstrate understanding?
- What should the student learn next?

## 3.2 What Bodhi is not

Bodhi is not:

- a generic ChatGPT clone;
- a chatbot with PDF upload;
- a traditional LMS;
- a large course-management platform;
- an unrestricted AI tutor that answers from general world knowledge;
- five independent chatbots communicating through free-form messages.

The uploaded textbook is the primary learning source, and the agents operate around the student's verified learning state.

---

# 4. Core Learning Philosophy

The central learning loop is:

```text
TEACH
  ↓
TEACH-BACK
  ↓
DIAGNOSE
  ↓
UPDATE MASTERY
  ↓
TARGETED PRACTICE
  ↓
TRANSFER
  ↓
REASSESS
  ↓
MASTERED?
  ├── YES → NEXT CONCEPT
  └── NO  → RETEACH
```

This loop is the heart of Bodhi.

The OCR, RAG system, knowledge graph, LLM, agents, database, UI, and practice engine all exist to support this loop.

---

# 5. High-Level Architecture

```text
                         ┌─────────────────────────┐
                         │       BODHI CORE        │
                         │  Learning Orchestrator  │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │  STUDENT LEARNING STATE │
                         │                         │
                         │  • Mastery             │
                         │  • Misconceptions      │
                         │  • Weak concepts       │
                         │  • Current objective   │
                         │  • Difficulty          │
                         │  • History             │
                         └────────────┬────────────┘
                                      │
              ┌───────────────────────┼────────────────────────┐
              │                       │                        │
              ▼                       ▼                        ▼
       ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
       │   AGENT 1   │         │   AGENT 2   │         │   AGENT 3   │
       │ KNOWLEDGE   │         │ PEDAGOGICAL │         │ DIAGNOSIS   │
       │ ARCHITECT   │         │    TUTOR    │         │    AGENT    │
       └──────┬──────┘         └──────┬──────┘         └──────┬──────┘
              │                       │                       │
              └───────────────────────┼───────────────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │ VERIFIED LEARNING STATE │
                         └────────────┬────────────┘
                                      │
                         ┌────────────┴────────────┐
                         │                         │
                         ▼                         ▼
                 ┌─────────────┐           ┌─────────────┐
                 │   AGENT 4   │           │   AGENT 5   │
                 │ PRACTICE &  │           │ MASTERY &   │
                 │  TRANSFER   │           │  REVISION   │
                 └─────────────┘           └─────────────┘
```

---

# 6. Complete End-to-End Student Flow

## 6.1 Stage 1 — Student enters Bodhi

The student sees a simple home screen.

```text
┌─────────────────────────────────────────────────────────┐
│                        BODHI                            │
│                                                         │
│              Learn from YOUR textbook                  │
│                                                         │
│   ┌───────────────────────────────────────────────┐    │
│   │                                               │    │
│   │        📚 Upload your textbook                │    │
│   │                                               │    │
│   │   [ Upload PDF ]     [ Upload Image ]         │    │
│   │                                               │    │
│   │              Drag & Drop                      │    │
│   │                                               │    │
│   └───────────────────────────────────────────────┘    │
│                                                         │
│   Language: Tamil ▼                                     │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

The UI should be simple enough for a school student.

---

# 7. Stage 2 — Textbook Upload

The student can provide:

- PDF;
- photographed textbook page;
- image;
- text.

The system determines the appropriate ingestion path.

```text
                    STUDENT INPUT
                         │
             ┌───────────┼───────────┐
             │           │           │
             ▼           ▼           ▼
            PDF        IMAGE        TEXT
             │           │           │
             ▼           ▼           │
       Text extraction  OCR          │
             │           │           │
             └───────────┴───────────┘
                         │
                         ▼
                  EXTRACTED CONTENT
```

---

# 8. Stage 3 — Knowledge Architect Agent

## 8.1 Purpose

Agent 1 turns the uploaded textbook into a machine-understandable learning world.

The minimum implementation is:

```text
PDF/Image
   ↓
Text Extraction / OCR
   ↓
Cleaning
   ↓
Chunking
   ↓
Embeddings
   ↓
Vector Store
   ↓
Evidence Retrieval
```

The enhanced implementation adds:

```text
Extracted Text
   ↓
Concept Extraction
   ↓
Relationship Extraction
   ↓
Knowledge Graph
   ↓
Evidence Mapping
```

---

# 9. Multimodal Extraction

The knowledge agent should preserve as much textbook structure as practical:

```text
Text
Tables
Equations
Diagrams
Page numbers
Headings
Captions
```

For the 24-hour MVP, text and page-level evidence are mandatory priorities.

Diagram understanding is a stretch goal and should not block the core flow.

---

# 10. Chunking

Extracted textbook text is divided into meaningful chunks.

Example:

```text
Page 12
   ↓
Heading: Photosynthesis
   ↓
Paragraph 1
Paragraph 2
Definition
Example
Figure caption
```

Chunks should retain metadata:

```json
{
  "chunk_id": "chunk_001",
  "page": 12,
  "section": "Photosynthesis",
  "text": "...",
  "document_id": "book_001"
}
```

This allows Bodhi to explain where its answer came from.

---

# 11. Embeddings and Vector Store

Each textbook chunk is converted into an embedding.

```text
Text Chunk
    ↓
Embedding Model
    ↓
Vector
    ↓
FAISS / Vector Store
```

When the student asks a question:

```text
Student Question
       ↓
Question Embedding
       ↓
Similarity Search
       ↓
Top Relevant Textbook Chunks
```

The retrieved evidence becomes the grounding context for the tutor.

---

# 12. Knowledge Graph

The enhanced Knowledge Architect also extracts concepts and relationships.

Example:

```text
                    PHOTOSYNTHESIS
                          │
          ┌───────────────┼────────────────┐
          │               │                │
          ▼               ▼                ▼
       requires         produces        occurs_in
          │               │                │
    ┌─────┼─────┐       ┌─┴────┐           ▼
    ▼     ▼     ▼       ▼      ▼      Chloroplast
Sunlight Water  CO₂   Glucose Oxygen
```

Each concept should have evidence.

```text
Concept
├── textbook page
├── exact evidence
├── prerequisites
├── dependent concepts
├── related concepts
├── examples
└── misconceptions
```

Important principle:

> The uploaded textbook evidence remains the authority. The knowledge graph is a structured representation of that evidence.

---

# 13. Evidence Store

Bodhi should maintain a link between concepts and the exact textbook material supporting them.

```text
Concept
   ↓
Evidence
   ↓
Document ID
   ↓
Page
   ↓
Text Chunk
```

This makes grounding explainable.

For example:

```text
Concept: Photosynthesis
Page: 12
Evidence:
"Green plants prepare food using..."
```

---

# 14. Stage 4 — Bodhi Creates the Learning World

After processing, the student sees:

```text
┌──────────────────────────────────────────────────────────┐
│                  YOUR TEXTBOOK                           │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Class 8 Science                                         │
│                                                          │
│  ✓ 24 pages processed                                    │
│  ✓ Concepts identified                                   │
│  ✓ Evidence indexed                                      │
│  ✓ Learning structure created                            │
│                                                          │
│  DETECTED TOPICS                                         │
│                                                          │
│  🌱 Plant Nutrition                                      │
│  ☀️ Photosynthesis                                      │
│  🧬 Chlorophyll                                          │
│  💧 Water & Minerals                                     │
│                                                          │
│                  [ Start Learning ]                      │
└──────────────────────────────────────────────────────────┘
```

This is not a full LMS course builder.

It is a structured learning path derived from the uploaded textbook.

---

# 15. Learning Path

The knowledge graph can provide a concept sequence.

Example:

```text
Plant Nutrition
      ↓
Photosynthesis
      ↓
Inputs & Outputs
      ↓
Chlorophyll
      ↓
Factors Affecting Photosynthesis
```

Prerequisites can influence the order.

If a student struggles with a prerequisite, Bodhi can temporarily return to that concept.

---

# 16. Stage 5 — Student Selects a Concept

Example:

```text
Photosynthesis
```

The system creates:

```text
Current Concept = Photosynthesis
Learning Objective = Understand photosynthesis
Language = Tamil
Difficulty = Initial / adaptive
```

The Student Learning State is initialized.

---

# 17. Student Learning State

This is the shared memory of the entire architecture.

Example:

```json
{
  "student_id": "student_001",
  "current_concept": "photosynthesis",
  "language": "ta",
  "mastery": {
    "photosynthesis": {
      "definition": 0.92,
      "inputs": 0.76,
      "glucose": 0.31,
      "oxygen": 0.45,
      "application": 0.38
    }
  },
  "misconceptions": [],
  "weak_concepts": [],
  "difficulty": "medium",
  "history": []
}
```

Every agent reads from or updates this structured state.

---

# 18. Stage 6 — Pedagogical Tutor Agent

## Purpose

Agent 2 is the actual teacher.

It should not simply answer:

```text
Question → LLM → Answer
```

Instead:

```text
Student State
      +
Current Concept
      +
Learning Objective
      +
Textbook Evidence
      ↓
Pedagogical Decision
      ↓
Teaching Action
```

Possible teaching actions:

```text
EXPLAIN
ANALOGY
ASK
HINT
EXAMPLE
COUNTER_EXAMPLE
SOCRATIC_QUESTION
RECAP
CHALLENGE
```

For the MVP, prioritize:

```text
EXPLAIN
ANALOGY
ASK
HINT
RECAP
CHALLENGE
```

---

# 19. Example — Teaching Photosynthesis

Student:

> What is photosynthesis?

Bodhi may respond in Tamil:

> "Photosynthesis-na plants sunlight, water, carbon dioxide use panni food prepare panra process."

Then it can add an analogy:

> "Oru plant-ku oru small kitchen irukku-nu imagine pannunga. Sunlight அந்த kitchen-ku required energy maadhiri."

The explanation is generated using retrieved textbook evidence.

---

# 20. Stage 7 — Student Can Ask Doubts at Any Time

The student can ask:

> Why does the plant need sunlight?

Flow:

```text
Student Question
       ↓
Bodhi Orchestrator
       ↓
Retrieval
       ↓
Relevant Textbook Evidence
       ↓
Knowledge Graph Context
       ↓
Tutor Agent
       ↓
LLM
       ↓
Grounded Explanation
```

The tutor should answer using the uploaded textbook as the source.

---

# 21. Out-of-Scope Grounding Guardrail

This is one of the most important judging scenarios.

If the student asks:

> Who discovered gravity?

and the uploaded textbook does not contain sufficient evidence, Bodhi must not invent an answer.

Flow:

```text
Question
   ↓
Retrieve Evidence
   ↓
Enough Relevant Evidence?
      /        \
    YES         NO
     │           │
     ▼           ▼
   Tutor     Grounding Guard
                 │
                 ▼
        "Not in your textbook"
```

UI:

```text
┌──────────────────────────────────────────────────────────┐
│ 🤔 I couldn't find this information in your textbook.   │
│                                                          │
│ Your uploaded material does not contain enough evidence │
│ for me to answer this reliably.                         │
│                                                          │
│ Try asking something related to this chapter.           │
└──────────────────────────────────────────────────────────┘
```

This is essential because the problem statement explicitly includes out-of-scope live questioning and treats hallucination as a heavy penalty.

---

# 22. Stage 8 — Teach-Back

After sufficient teaching, Bodhi asks the student to explain the concept.

```text
┌──────────────────────────────────────────────────────────┐
│                    🧠 YOUR TURN                          │
│                                                          │
│ Explain photosynthesis in your own words.                │
│                                                          │
│ Don't worry about using textbook language.               │
│                                                          │
│ ┌──────────────────────────────────────────────────────┐ │
│ │ Plants use sunlight...                               │ │
│ └──────────────────────────────────────────────────────┘ │
│                                                          │
│             [ Check My Understanding ]                  │
└──────────────────────────────────────────────────────────┘
```

The student response becomes new learning evidence.

---

# 23. Stage 9 — Diagnosis Agent

## Purpose

Agent 3 answers:

> What does this student actually understand?

It does not simply determine:

```text
Correct / Wrong
```

Instead:

```text
Student Answer
      ↓
LLM extracts claims
      ↓
Concept Mapping
      ↓
Knowledge Graph
      ↓
Textbook Evidence
      ↓
Verification
      ↓
Learning Evidence
```

---

# 24. Diagnosis Output

Example student answer:

> "Plants use sunlight and oxygen to make food."

Diagnosis:

```text
UNDERSTANDS
✓ Plants make food
✓ Sunlight is involved

PARTIAL
△ Water
△ Carbon dioxide

MISCONCEPTION
✗ Oxygen is an input

CONFIDENCE
0.87
```

Then update:

```text
Photosynthesis
├── definition       92%
├── inputs           76%
├── glucose          31%
├── oxygen           45%
└── application      38%
```

---

# 25. Hybrid Diagnosis Architecture

The LLM should not directly decide mastery.

Recommended architecture:

```text
Student Answer
      ↓
LLM
      ↓
Structured Claims
      ↓
Knowledge Graph
      +
Textbook Evidence
      ↓
Verification / Rules / Scoring
      ↓
Student Learning State
```

The LLM is responsible for extracting and interpreting free-text evidence.

The verification layer determines how that evidence maps to the known concept structure.

---

# 26. Stage 10 — Diagnosis Feedback

UI:

```text
┌──────────────────────────────────────────────────────────┐
│                  YOUR UNDERSTANDING                      │
│                                                          │
│                         62%                              │
│                                                          │
│ ✓ You understood                                         │
│   • Sunlight is involved                                 │
│   • Plants prepare food                                  │
│                                                          │
│ ⚠ Misconception                                          │
│                                                          │
│   You said plants use oxygen to make food.               │
│                                                          │
│   According to your textbook, oxygen is produced         │
│   during photosynthesis.                                 │
│                                                          │
│              [ Learn This Again ]                        │
└──────────────────────────────────────────────────────────┘
```

The student should immediately understand:

- what they know;
- what they got partially right;
- what they misunderstood;
- what they should do next.

---

# 27. Stage 11 — Adaptive Reteaching

The orchestrator reads the updated state.

```text
Mastery = 62%
Misconception = Oxygen is an input
       ↓
Is the concept sufficiently understood?
       ↓
NO
       ↓
Choose new teaching strategy
```

Possible sequence:

```text
First attempt → Explanation
       ↓
Weak understanding
       ↓
Second attempt → Analogy
       ↓
Still weak
       ↓
Third attempt → Example
       ↓
Student answers simpler question
       ↓
Diagnosis
```

The tutor should not blindly repeat the same explanation.

---

# 28. Stage 12 — Practice & Transfer Agent

Agent 4 generates evidence of learning.

The required practice set is:

```text
5 MCQs
+
2 Short Answers
```

It can additionally use:

```text
Recall
Explain
Apply
Transfer
Teach
```

---

# 29. Practice Levels

## Level 1 — Recall

> What is photosynthesis?

## Level 2 — Explain

> Explain photosynthesis in your own words.

## Level 3 — Apply

> What happens to a plant kept without sunlight?

## Level 4 — Transfer

> A plant receives water and CO₂ but is kept in complete darkness. Predict what happens and explain why.

## Level 5 — Teach

> Explain photosynthesis to a 10-year-old.

These different forms produce richer evidence of mastery than a single quiz score.

---

# 30. Misconception-Based Distractors

The Practice Agent should use known misconceptions.

Suppose:

```text
Known misconception:
oxygen = food
```

Then:

```text
Question:
Which substance is produced as food during photosynthesis?

A. Glucose        ← Correct
B. Oxygen         ← Misconception-based distractor
C. Water
D. Carbon dioxide
```

If the student selects oxygen:

```text
❌ Not quite.

Oxygen is produced during photosynthesis,
but glucose is the food produced by the plant.

Let's revisit this concept.
```

This creates a closed loop between diagnosis and practice.

---

# 31. Adaptive Difficulty

The system can begin with a simple rule-based difficulty controller.

```text
Score >= 80%
    ↓
Increase difficulty

50%–79%
    ↓
Maintain difficulty

< 50%
    ↓
Reduce difficulty
+ reteach weak concept
```

This is sufficient for the MVP.

The important part is that the next question is determined by actual student evidence.

---

# 32. Stage 13 — Application and Transfer

After basic practice, Bodhi can provide a transfer task.

Example:

```text
A plant receives water and carbon dioxide
but is kept in complete darkness.

What would happen?
Explain why.
```

The student must apply the concept to a new situation.

The response becomes additional evidence for the Diagnosis Agent.

---

# 33. Stage 14 — Mastery & Revision Agent

Agent 5 answers:

> What should the student learn next?

It looks at:

```text
Current mastery
+
Weak concepts
+
Prerequisites
+
Recent performance
```

Example:

```text
Photosynthesis
      │
      ├── Definition       92%
      ├── Inputs           84%
      ├── Glucose          76%
      ├── Oxygen           88%
      └── Application      61%
```

Overall:

```text
Mastery = 82%
```

The system can now move to the next concept.

---

# 34. Prerequisite Repair

Suppose:

```text
Current concept = Photosynthesis

Prerequisite:
Plant nutrition

Plant nutrition mastery = 35%
```

Then:

```text
                    PHOTOSYNTHESIS
                          │
                    prerequisite
                          │
                          ▼
                   PLANT NUTRITION
                          │
                       35%
                          │
                          ▼
                    REPAIR FIRST
```

Bodhi should temporarily return to the prerequisite instead of forcing the student forward.

---

# 35. Revision Scheduling

Persistent revision scheduling is a stretch capability.

If implemented:

```text
Mastery = 65%
Retention risk = HIGH
Prerequisite dependency = HIGH
```

Possible schedule:

```text
Review 1 → 1 day
Review 2 → 3 days
Review 3 → 7 days
```

This should only be added after the mandatory PS-S01 functionality is stable.

---

# 36. Complete UI Flow

The student-facing application can be kept to approximately seven main screens.

```text
1. HOME
   ↓
2. PROCESSING
   ↓
3. TEXTBOOK / TOPICS
   ↓
4. LEARNING / TUTOR
   ↓
5. TEACH-BACK
   ↓
6. DIAGNOSIS / FEEDBACK
   ↓
7. PRACTICE
   ↓
8. MASTERY / NEXT TOPIC
```

---

# 37. UI Screen 1 — Home

```text
┌──────────────────────────────────────────────────────────┐
│                        BODHI                             │
│                                                          │
│              Learn from YOUR textbook                   │
│                                                          │
│       [ 📄 Upload PDF ]    [ 📷 Upload Image ]           │
│                                                          │
│                 Drag & Drop                              │
│                                                          │
│ Language: Tamil ▼                                        │
└──────────────────────────────────────────────────────────┘
```

---

# 38. UI Screen 2 — Processing

```text
┌──────────────────────────────────────────────────────────┐
│                 Preparing your textbook                  │
│                                                          │
│ ✓ Document uploaded                                      │
│ ✓ Text extracted                                         │
│ ✓ Concepts identified                                    │
│ ✓ Textbook evidence indexed                              │
│ ✓ Learning structure created                             │
│                                                          │
│                  Almost ready...                         │
└──────────────────────────────────────────────────────────┘
```

---

# 39. UI Screen 3 — Textbook Topics

```text
┌──────────────────────────────────────────────────────────┐
│                    YOUR TEXTBOOK                         │
│                                                          │
│ Plant Nutrition                                          │
│                                                          │
│ ✓ Photosynthesis                                         │
│ ○ Chlorophyll                                            │
│ ○ Factors affecting photosynthesis                       │
│ ○ Water and minerals                                     │
│                                                          │
│             [ Start Learning ]                           │
└──────────────────────────────────────────────────────────┘
```

---

# 40. UI Screen 4 — Learning

```text
┌──────────────────────────────────────────────────────────┐
│                     BODHI                                │
│                                                          │
│ 🌱 Photosynthesis                                        │
│                                                          │
│ Photosynthesis-na plants sunlight, water, carbon        │
│ dioxide use panni food prepare panra process.           │
│                                                          │
│ Think of the plant like a small kitchen...              │
│                                                          │
│ 📖 Textbook evidence                                     │
│ Page 12                                                  │
│                                                          │
│ [ Ask a doubt ]        [ I understand → ]               │
└──────────────────────────────────────────────────────────┘
```

---

# 41. UI Screen 5 — Teach-Back

```text
┌──────────────────────────────────────────────────────────┐
│                    🧠 YOUR TURN                          │
│                                                          │
│ Explain photosynthesis in your own words.                │
│                                                          │
│ ┌──────────────────────────────────────────────────────┐ │
│ │                                                      │ │
│ │ Type your answer...                                  │ │
│ │                                                      │ │
│ └──────────────────────────────────────────────────────┘ │
│                                                          │
│             [ Check My Understanding ]                  │
└──────────────────────────────────────────────────────────┘
```

---

# 42. UI Screen 6 — Diagnosis

```text
┌──────────────────────────────────────────────────────────┐
│                  YOUR UNDERSTANDING                      │
│                                                          │
│                        62%                               │
│                                                          │
│ ✓ UNDERSTOOD                                             │
│   Sunlight is involved                                   │
│                                                          │
│ △ PARTIALLY UNDERSTOOD                                   │
│   Water and CO₂                                          │
│                                                          │
│ ⚠ MISCONCEPTION                                          │
│   Oxygen is an input                                     │
│                                                          │
│ 💡 Let's fix this concept.                              │
│                                                          │
│                [ Learn Again ]                           │
└──────────────────────────────────────────────────────────┘
```

---

# 43. UI Screen 7 — Practice

```text
┌──────────────────────────────────────────────────────────┐
│                  PRACTICE ROUND                          │
│                                                          │
│ Question 1 / 7                                           │
│                                                          │
│ Which substance is produced as food during              │
│ photosynthesis?                                          │
│                                                          │
│ ○ Oxygen                                                 │
│ ○ Glucose                                                │
│ ○ Water                                                  │
│ ○ Carbon dioxide                                         │
│                                                          │
│                    [ Submit ]                            │
└──────────────────────────────────────────────────────────┘
```

---

# 44. UI Screen 8 — Mastery

```text
┌──────────────────────────────────────────────────────────┐
│                  YOUR MASTERY                            │
│                                                          │
│ Photosynthesis                              82%          │
│ ████████████████████████████████████████                │
│                                                          │
│ Definition                                   92%         │
│ Inputs                                       84%         │
│ Glucose                                      76%         │
│ Oxygen                                       88%         │
│ Application                                  61%         │
│                                                          │
│ Next concept: Chlorophyll                                │
│                                                          │
│                 [ Continue Learning ]                    │
└──────────────────────────────────────────────────────────┘
```

---

# 45. Complete Backend + Agent Flow

```text
                           STUDENT
                              │
                              ▼
                     Upload PDF / Image
                              │
                              ▼
                    ┌──────────────────┐
                    │   BODHI CORE     │
                    │   ORCHESTRATOR   │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │     AGENT 1      │
                    │ KNOWLEDGE        │
                    │ ARCHITECT        │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
             OCR        Extraction       Concepts
              │              │              │
              └──────────────┼──────────────┘
                             ▼
                    ┌──────────────────┐
                    │ EVIDENCE STORE   │
                    │                  │
                    │ Vector Store     │
                    │ Knowledge Graph  │
                    └────────┬─────────┘
                             │
                             ▼
                        BODHI READY
                             │
                             ▼
                    ┌──────────────────┐
                    │     AGENT 2      │
                    │ PEDAGOGICAL      │
                    │ TUTOR            │
                    └────────┬─────────┘
                             │
                      Teach / Explain
                             │
                             ▼
                          STUDENT
                             │
                    ┌────────┴────────┐
                    │                 │
                    ▼                 ▼
                 Question          Teach-back
                    │                 │
                    ▼                 ▼
                   RAG          AGENT 3
                    │          DIAGNOSIS
                    ▼              │
                 Answer             ▼
                              Verified Evidence
                                    │
                                    ▼
                         STUDENT LEARNING STATE
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
                AGENT 2         AGENT 4          AGENT 5
                RETEACH         PRACTICE         MASTERY
                                    │               │
                                    ▼               ▼
                              5 MCQs + 2 SA     Next Action
                                    │
                                    ▼
                              STUDENT ANSWERS
                                    │
                                    ▼
                                AGENT 3
                                    │
                                    ▼
                             UPDATED STATE
                                    │
                                    ▼
                                NEXT STEP
```

---

# 46. Agent Responsibilities

## Agent 1 — Knowledge Architect

### Input

- PDF
- Image
- Text

### Processing

- OCR
- extraction
- cleaning
- chunking
- embeddings
- concept extraction
- relationship extraction
- evidence mapping

### Output

```text
Textbook Knowledge
+
Evidence Store
+
Knowledge Graph
```

---

## Agent 2 — Pedagogical Tutor

### Input

```text
Student State
+
Current Concept
+
Learning Objective
+
Textbook Evidence
```

### Decision

```text
EXPLAIN
ANALOGY
ASK
HINT
EXAMPLE
RECAP
CHALLENGE
```

### Output

```text
Teaching action
```

---

## Agent 3 — Diagnosis Agent

### Input

```text
Student Answer
+
Current Concept
+
Textbook Evidence
+
Knowledge Graph
```

### Output

```text
Understood concepts
Partial concepts
Misconceptions
Missing concepts
Confidence
Mastery evidence
```

---

## Agent 4 — Practice & Transfer

### Input

```text
Student Learning State
+
Weak Concepts
+
Known Misconceptions
+
Current Difficulty
```

### Output

```text
5 MCQs
2 Short Answers
Optional transfer tasks
Misconception-based distractors
Wrong-answer explanations
```

---

## Agent 5 — Mastery & Revision

### Input

```text
All learning evidence
+
Prerequisites
+
Current mastery
+
Recent performance
```

### Output

```text
Next concept
Difficulty
Repair prerequisite
Practice recommendation
Optional revision schedule
```

---

# 47. Bodhi Core — Learning Orchestrator

The orchestrator coordinates all agents.

It should not itself become another unrestricted LLM.

Its job is workflow control.

Example:

```text
if document_not_processed:
    call Knowledge Agent

elif student_has_question:
    retrieve_evidence()
    call Tutor Agent

elif student_submitted_teachback:
    call Diagnosis Agent
    update_learning_state()

elif mastery_low:
    call Tutor Agent with reteaching strategy

elif ready_for_practice:
    call Practice Agent

elif practice_completed:
    call Diagnosis Agent
    update_learning_state()
    call Mastery Agent
```

---

# 48. Shared State Instead of Agent-to-Agent Chat

The agents should not communicate using long natural-language messages.

Bad:

```text
Agent 1:
"I think the student may understand..."

Agent 2:
"Okay, perhaps we should..."

Agent 3:
"I believe..."
```

Better:

```text
Shared StudentLearningState
```

Example:

```json
{
  "concept": "photosynthesis",
  "mastery": 0.62,
  "misconceptions": [
    {
      "concept": "oxygen",
      "belief": "oxygen is an input",
      "confidence": 0.87
    }
  ],
  "weak_concepts": [
    "glucose",
    "application"
  ],
  "difficulty": "medium",
  "next_action": "RETEACH"
}
```

This makes the architecture deterministic, testable, and easier to debug.

---

# 49. Recommended Technical Architecture

For a 24-hour implementation, use a modular monolithic backend rather than five independent microservices.

```text
backend/
│
├── app/
│   ├── main.py
│   │
│   ├── orchestrator/
│   │   └── learning_orchestrator.py
│   │
│   ├── agents/
│   │   ├── knowledge_agent.py
│   │   ├── tutor_agent.py
│   │   ├── diagnosis_agent.py
│   │   ├── practice_agent.py
│   │   └── mastery_agent.py
│   │
│   ├── rag/
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   └── retrieval.py
│   │
│   ├── knowledge/
│   │   ├── graph.py
│   │   └── evidence.py
│   │
│   ├── state/
│   │   └── student_state.py
│   │
│   ├── services/
│   │   ├── ocr_service.py
│   │   ├── document_service.py
│   │   └── llm_service.py
│   │
│   ├── routes/
│   │   ├── documents.py
│   │   ├── tutor.py
│   │   ├── diagnosis.py
│   │   ├── practice.py
│   │   └── mastery.py
│   │
│   └── prompts/
│       ├── tutor_prompts.py
│       ├── diagnosis_prompts.py
│       └── practice_prompts.py
│
└── requirements.txt
```

Frontend:

```text
frontend/
│
├── src/
│   ├── pages/
│   │   ├── Home.jsx
│   │   ├── Processing.jsx
│   │   ├── Textbook.jsx
│   │   ├── Learn.jsx
│   │   ├── TeachBack.jsx
│   │   ├── Practice.jsx
│   │   └── Mastery.jsx
│   │
│   ├── components/
│   │   ├── UploadBox.jsx
│   │   ├── TopicCard.jsx
│   │   ├── TutorMessage.jsx
│   │   ├── EvidenceCard.jsx
│   │   ├── TeachBackBox.jsx
│   │   ├── DiagnosisCard.jsx
│   │   ├── QuizQuestion.jsx
│   │   └── MasteryChart.jsx
│   │
│   ├── services/
│   │   └── api.js
│   │
│   ├── App.jsx
│   └── index.css
```

---

# 50. Suggested API Flow

## Upload

```http
POST /documents/upload
```

Input:

```text
PDF / Image
```

Output:

```json
{
  "document_id": "doc_001",
  "status": "processing"
}
```

---

## Processing Status

```http
GET /documents/{document_id}/status
```

Output:

```json
{
  "status": "ready",
  "pages": 24,
  "concepts": 86
}
```

---

## Get Topics

```http
GET /documents/{document_id}/topics
```

---

## Ask Question

```http
POST /tutor/ask
```

Input:

```json
{
  "document_id": "doc_001",
  "concept": "photosynthesis",
  "question": "Why does the plant need sunlight?",
  "language": "ta"
}
```

---

## Teach

```http
POST /tutor/teach
```

Input:

```json
{
  "concept": "photosynthesis",
  "strategy": "ANALOGY",
  "language": "ta"
}
```

---

## Teach-back

```http
POST /diagnosis/teachback
```

Input:

```json
{
  "concept": "photosynthesis",
  "answer": "Plants use sunlight and oxygen to make food."
}
```

---

## Generate Practice

```http
POST /practice/generate
```

Output:

```json
{
  "mcqs": 5,
  "short_answers": 2
}
```

---

## Update Mastery

```http
POST /mastery/update
```

---

## Get Student State

```http
GET /students/{student_id}/state
```

---

# 51. Database / State Model

A minimal implementation can use:

```text
students
documents
document_chunks
concepts
evidence
learning_sessions
student_concept_mastery
misconceptions
practice_questions
practice_attempts
```

Important relationships:

```text
Student
   │
   ├── Learning Sessions
   │
   └── Concept Mastery
             │
             ├── Concept
             └── Misconceptions

Document
   │
   ├── Chunks
   ├── Concepts
   └── Evidence
```

---

# 52. Core Data Model

## Concept

```json
{
  "id": "concept_001",
  "name": "Photosynthesis",
  "document_id": "doc_001",
  "page": 12,
  "evidence": "..."
}
```

## Student Concept Mastery

```json
{
  "student_id": "student_001",
  "concept_id": "concept_001",
  "mastery": 0.82,
  "last_updated": "...",
  "evidence_count": 8
}
```

## Misconception

```json
{
  "student_id": "student_001",
  "concept_id": "oxygen",
  "belief": "oxygen is an input",
  "confidence": 0.87,
  "status": "active"
}
```

---

# 53. Grounding Architecture

The most important AI safety/quality flow is:

```text
Student Question
      ↓
Query Embedding
      ↓
Retrieve Textbook Evidence
      ↓
Similarity / Relevance Threshold
      ↓
Enough Evidence?
   ┌──┴──┐
  YES    NO
   │      │
   ▼      ▼
 Tutor   Refuse
   │
   ▼
LLM receives ONLY relevant evidence
   │
   ▼
Answer
   │
   ▼
Evidence / Page Reference
```

The LLM should not be allowed to silently fill missing textbook information with general knowledge.

---

# 54. Diagnosis Architecture

The diagnosis flow should be:

```text
Student Answer
      ↓
LLM extracts claims
      ↓
Normalize claims
      ↓
Map claims to concepts
      ↓
Compare against textbook evidence
      ↓
Compare against knowledge graph
      ↓
Determine:
   • Correct
   • Partial
   • Missing
   • Misconception
      ↓
Update Student Learning State
```

---

# 55. Mastery Calculation

For the MVP, mastery can be a weighted evidence score.

Example:

```text
Teach-back             30%
MCQ performance        25%
Short answers          20%
Application            15%
Transfer               10%
```

A concept can then have:

```text
Mastery = weighted evidence score
```

This is a product design decision for our implementation, not a requirement stated by the PS.

The important point is that mastery should be based on **multiple pieces of evidence**, not a single answer.

---

# 56. Agent Priority for the 24-Hour Hackathon

## P0 — Mandatory

### Agent 1

- PDF/image ingestion
- OCR
- extraction
- chunking
- embeddings
- RAG
- grounding guardrail

### Agent 2

- regional-language teaching
- explanation
- analogy
- grounded answers

### Agent 3

- teach-back
- misconception detection
- mastery update

### Agent 4

- 5 MCQs
- 2 short answers
- adaptive difficulty
- wrong-answer explanations

### Student State

- concept mastery
- misconceptions
- current difficulty
- weak concepts

---

# 57. P1 — Differentiation

After P0 works:

- knowledge graph;
- evidence graph;
- misconception-based distractors;
- transfer questions;
- prerequisite-aware learning;
- mastery dashboard;
- topic learning path.

---

# 58. P2 — Stretch

Only if the complete P0 flow is stable:

- voice mode;
- persistent revision scheduling;
- diagram/figure explanation;
- richer long-term learner memory.

The problem statement explicitly identifies these as stretch goals.

---

# 59. 24-Hour Build Sequence

## Hour 0–1

Architecture and repository setup.

Deliverables:

- frontend project;
- backend project;
- environment;
- API skeleton;
- shared state model.

## Hour 1–4

Knowledge ingestion.

```text
PDF/Image
→ OCR/extraction
→ text
→ chunks
```

## Hour 4–7

RAG.

```text
chunks
→ embeddings
→ FAISS
→ retrieval
→ grounded answer
```

## Hour 7–10

Tutor Agent.

```text
retrieved evidence
→ teaching
→ Tamil explanation
→ analogy
```

## Hour 10–13

Diagnosis Agent.

```text
teach-back
→ claim extraction
→ misconception
→ mastery state
```

## Hour 13–15

Practice Agent.

```text
5 MCQs
+
2 short answers
+
difficulty adaptation
```

## Hour 15–19

Frontend.

Build:

```text
Home
Processing
Topics
Learning
Teach-back
Diagnosis
Practice
Mastery
```

## Hour 19–21

Full integration.

```text
Upload
→ Knowledge
→ Teach
→ Teach-back
→ Diagnose
→ Practice
→ Mastery
```

## Hour 21–22

Adversarial testing.

Test:

- correct questions;
- irrelevant questions;
- out-of-scope questions;
- correct teach-back;
- intentionally wrong teach-back;
- messy free-text answers;
- wrong MCQ options;
- adaptive difficulty.

## Hour 22–23

UI polish.

## Hour 23–24

Demo rehearsal and bug fixing.

Do not introduce major new features during the final hour.

---

# 60. Judge Demo Flow

The strongest live demo should be:

```text
1. Upload a real textbook chapter
          ↓
2. Show processing
          ↓
3. Show detected topics
          ↓
4. Select Photosynthesis
          ↓
5. Ask a textbook-grounded question
          ↓
6. Bodhi explains in Tamil
          ↓
7. Ask an out-of-scope question
          ↓
8. Bodhi refuses to hallucinate
          ↓
9. Bodhi asks teach-back
          ↓
10. Deliberately give an incorrect answer
          ↓
11. Bodhi identifies exact misconception
          ↓
12. Bodhi reteaches using a different strategy
          ↓
13. Generate 5 MCQs + 2 short answers
          ↓
14. Answer one incorrectly
          ↓
15. Show misconception-aware feedback
          ↓
16. Show updated mastery
          ↓
17. Show next recommended concept
```

---

# 61. Why the Demo Is Strong

The demo directly exercises the official requirements:

```text
Grounding               → Upload + question
Regional language       → Tamil teaching
Teach-back              → Student explanation
Misconception           → Deliberately wrong answer
Adaptive practice       → 5 MCQs + 2 short answers
Grounding guardrail     → Out-of-scope question
UX                      → Simple student workflow
```

This is much better than spending the demo showing architecture slides.

---

# 62. What We Should Say About the Five Agents

Do not pitch the product as:

> "We built five AI chatbots."

Instead:

> **"Bodhi uses five specialized agents operating over a shared student learning state. Each agent performs a specific learning function: understanding the textbook, deciding how to teach, diagnosing misconceptions, generating evidence of learning, and deciding what the student should learn next."**

The important part is that the agents are **specialized workers**, not independent conversational personalities.

---

# 63. What Makes Bodhi Agentic

The agentic behavior is demonstrated by decisions.

For example:

```text
Student struggles
      ↓
Diagnosis Agent detects misconception
      ↓
Learning State changes
      ↓
Tutor Agent chooses ANALOGY
      ↓
Student improves
      ↓
Practice Agent increases difficulty
      ↓
Student fails transfer task
      ↓
Diagnosis Agent identifies weak application
      ↓
Mastery Agent recommends targeted repair
```

The system is responding to changing student state.

That is the core agentic behavior.

---

# 64. What We Must Avoid

Do not allow scope creep.

## Do not prioritize:

- full LMS;
- teacher administration;
- complex authentication;
- payment system;
- social learning;
- large course marketplace;
- generic web search;
- unrestricted chatbot mode;
- training an LLM from scratch;
- five separate backend services;
- ten-language support;
- complex reinforcement learning.

Every feature must answer:

> **Does this improve grounded teaching, teach-back diagnosis, adaptive practice, or verified mastery?**

If not, it is probably outside the 24-hour MVP.

---

# 65. Final Product Definition

Bodhi can be summarized as:

```text
                    BODHI
                      │
                      ▼
              Student's Textbook
                      │
                      ▼
             Knowledge Architect
                      │
                      ▼
        Grounded Learning Environment
                      │
                      ▼
             Pedagogical Tutor
                      │
                      ▼
                  Teaching
                      │
                      ▼
                 Teach-back
                      │
                      ▼
                 Diagnosis
                      │
                      ▼
            Verified Learning State
                      │
             ┌────────┴────────┐
             ▼                 ▼
          Practice           Mastery
             │                 │
             └────────┬────────┘
                      ▼
               Next Learning Step
                      │
                      ▼
                    BODHI
```

---

# 66. The Core USP

The strongest one-line description is:

> **Bodhi doesn't stop when it gives the student an answer. It verifies whether the student understood the concept, identifies what they misunderstood, and adapts what they learn next — all grounded in their own textbook.**

---

# 67. Final Architecture Principle

The five agents should always serve one objective:

```text
                  ┌────────────────────────┐
                  │ VERIFIED STUDENT       │
                  │       MASTERY          │
                  └───────────▲────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
                 Evidence            Learning
                    │                   │
                    ▼                   ▼
             Diagnosis Agent      Tutor Agent
                    │                   │
                    └─────────┬─────────┘
                              │
                         Student State
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
          Knowledge        Practice         Mastery
           Agent            Agent            Agent
```

**Bodhi is therefore not "five agents plus a chatbot."**

It is a **closed-loop, textbook-grounded adaptive learning system** in which the five agents collectively move the student from:

```text
"I don't know"
      ↓
"I understand the explanation"
      ↓
"I can explain it"
      ↓
"I can apply it"
      ↓
"I can transfer it"
      ↓
"I have verified mastery"
```

That is the architecture we should build.

---

# 68. Implementation Lock

For the 24-hour build, the architecture should be considered locked as follows:

```text
MANDATORY CORE
────────────────────────────────────────
✓ Textbook PDF/Image ingestion
✓ OCR / extraction
✓ Evidence store
✓ RAG
✓ Grounding guardrail
✓ Regional-language tutor
✓ Teach-back
✓ Misconception diagnosis
✓ Student Learning State
✓ 5 MCQs
✓ 2 short answers
✓ Adaptive difficulty
✓ Wrong-answer explanations
✓ Mastery / next-action logic


DIFFERENTIATION
────────────────────────────────────────
✓ Knowledge Graph
✓ Evidence-linked concepts
✓ Misconception-aware distractors
✓ Transfer questions
✓ Prerequisite-aware learning
✓ Mastery dashboard


STRETCH
────────────────────────────────────────
○ Voice
○ Revision scheduling
○ Long-term memory
○ Diagram understanding
```

The golden rule for development is:

> **Finish the mandatory core completely before touching the stretch goals.**
