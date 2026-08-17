from app.prompts.tutor_prompts import ASK_SYSTEM, TEACH_SYSTEM, build_ask_prompt, build_teach_prompt, refusal_message
from app.rag.retrieval import format_evidence, retrieve
from app.services.llm_service import generate_json

STRATEGY_SEQUENCE = ["EXPLAIN", "ANALOGY", "EXAMPLE", "RECAP"]


def next_strategy(index: int) -> str:
    return STRATEGY_SEQUENCE[min(index, len(STRATEGY_SEQUENCE) - 1)]


def teach(document_id: str, concept: str, language: str, strategy: str, weak_points: list[str]) -> dict:
    retrieval = retrieve(document_id, concept, top_k=5)
    if not retrieval["grounded"]:
        return {
            "grounded": False,
            "teaching_action": "REFUSE",
            "explanation": refusal_message(language),
            "evidence_pages": [],
        }
    evidence_text = format_evidence(retrieval["chunks"])
    prompt = build_teach_prompt(concept, strategy, language, evidence_text, weak_points)
    result = generate_json(TEACH_SYSTEM, prompt)
    result["grounded"] = True
    result.setdefault("evidence_pages", sorted({c["page"] for c in retrieval["chunks"]}))
    return result


def ask(document_id: str, concept: str, question: str, language: str) -> dict:
    retrieval = retrieve(document_id, question, top_k=5)
    if not retrieval["grounded"]:
        return {"grounded": False, "answer": refusal_message(language), "evidence_pages": []}
    evidence_text = format_evidence(retrieval["chunks"])
    prompt = build_ask_prompt(concept, question, language, evidence_text)
    result = generate_json(ASK_SYSTEM, prompt)
    result["grounded"] = True
    result.setdefault("evidence_pages", sorted({c["page"] for c in retrieval["chunks"]}))
    return result
