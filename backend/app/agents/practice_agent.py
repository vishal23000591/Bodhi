from app.prompts.practice_prompts import GRADE_SA_SYSTEM, PRACTICE_SYSTEM, build_grade_prompt, build_prompt
from app.rag.retrieval import format_evidence, retrieve
from app.services.llm_service import generate_json


def generate_practice(document_id: str, concept: str, language: str, misconceptions: list[str], difficulty: str) -> dict:
    retrieval = retrieve(document_id, concept, top_k=6)
    evidence_text = format_evidence(retrieval["chunks"]) if retrieval["grounded"] else concept
    prompt = build_prompt(concept, language, evidence_text, misconceptions, difficulty)
    result = generate_json(PRACTICE_SYSTEM, prompt, max_tokens=2200)
    result.setdefault("mcqs", [])
    result.setdefault("short_answers", [])
    return result


def grade_short_answer(question: str, model_answer: str, student_answer: str, language: str) -> dict:
    prompt = build_grade_prompt(question, model_answer, student_answer, language)
    result = generate_json(GRADE_SA_SYSTEM, prompt, max_tokens=300)
    result.setdefault("correct", False)
    result.setdefault("score", 0.0)
    result.setdefault("feedback", "")
    return result


_LEVELS = ["easy", "medium", "hard"]


def adjust_difficulty(current: str, score_ratio: float) -> str:
    idx = _LEVELS.index(current) if current in _LEVELS else 1
    if score_ratio >= 0.8:
        idx = min(idx + 1, len(_LEVELS) - 1)
    elif score_ratio < 0.5:
        idx = max(idx - 1, 0)
    return _LEVELS[idx]
