from app.prompts.knowledge_prompts import CONCEPT_EXTRACTION_SYSTEM, build_user_prompt
from app.services.llm_service import generate_json

_BATCH_CHAR_LIMIT = 6000


def _batch_pages(pages: list[dict]) -> list[str]:
    batches: list[str] = []
    current: list[str] = []
    current_len = 0
    for p in pages:
        entry = f"[Page {p['page']}]\n{p['text']}"
        if current_len + len(entry) > _BATCH_CHAR_LIMIT and current:
            batches.append("\n\n".join(current))
            current, current_len = [], 0
        current.append(entry)
        current_len += len(entry)
    if current:
        batches.append("\n\n".join(current))
    return batches


def extract_concepts(pages: list[dict]) -> list[dict]:
    """Runs the Knowledge Architect over all pages, returns a de-duplicated concept list."""
    all_concepts: dict[str, dict] = {}
    for batch_text in _batch_pages(pages):
        try:
            result = generate_json(CONCEPT_EXTRACTION_SYSTEM, build_user_prompt(batch_text), max_tokens=3000)
        except Exception:
            continue
        for c in result.get("concepts", []):
            name = (c.get("name") or "").strip()
            if not name:
                continue
            if name not in all_concepts:
                all_concepts[name] = {
                    "name": name,
                    "page": c.get("page"),
                    "evidence": c.get("evidence", ""),
                    "prerequisites": c.get("prerequisites", []) or [],
                    "dependents": c.get("dependents", []) or [],
                    "related": c.get("related", []) or [],
                    "examples": c.get("examples", []) or [],
                }
    return list(all_concepts.values())
