from app.config import settings
from app.rag import vector_store


def retrieve(document_id: str, question: str, top_k: int = 5) -> dict:
    """Grounding guardrail: if the best match is below threshold, return grounded=False."""
    results = vector_store.query(document_id, question, top_k=top_k)
    if not results or results[0]["similarity"] < settings.grounding_threshold:
        return {"grounded": False, "chunks": []}
    return {"grounded": True, "chunks": results}


def format_evidence(chunks: list[dict]) -> str:
    parts = []
    for c in chunks:
        parts.append(f"[Page {c['page']}] {c['text']}")
    return "\n\n".join(parts)
