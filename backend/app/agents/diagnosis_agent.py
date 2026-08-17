from app.graph.state_schema import DiagnosisResult, Misconception
from app.prompts.diagnosis_prompts import DIAGNOSIS_SYSTEM, build_prompt
from app.rag.retrieval import format_evidence, retrieve
from app.services.llm_service import generate_json


def diagnose(document_id: str, concept: str, language: str, student_answer: str) -> DiagnosisResult:
    retrieval = retrieve(document_id, concept, top_k=6)
    evidence_text = format_evidence(retrieval["chunks"]) if retrieval["grounded"] else concept
    prompt = build_prompt(concept, language, student_answer, evidence_text)
    raw = generate_json(DIAGNOSIS_SYSTEM, prompt)

    misconceptions = [
        Misconception(
            concept=m.get("concept", concept),
            belief=m.get("belief", ""),
            confidence=float(m.get("confidence", 0.5)),
        )
        for m in raw.get("misconceptions", [])
    ]

    return DiagnosisResult(
        understood=raw.get("understood", []),
        partial=raw.get("partial", []),
        missing=raw.get("missing", []),
        misconceptions=misconceptions,
        confidence=float(raw.get("confidence", 0.5)),
        mastery_delta=float(raw.get("mastery_delta", 0.0)),
        feedback=raw.get("feedback", ""),
    )
