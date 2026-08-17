from app.db import concepts_col


def save_concepts(document_id: str, concepts: list[dict]) -> None:
    concepts_col.delete_many({"document_id": document_id})
    if not concepts:
        return
    docs = [{**c, "document_id": document_id} for c in concepts]
    concepts_col.insert_many(docs)


def list_concepts(document_id: str) -> list[dict]:
    docs = list(concepts_col.find({"document_id": document_id}, {"_id": 0}))
    return docs


def get_concept(document_id: str, name: str) -> dict | None:
    return concepts_col.find_one({"document_id": document_id, "name": name}, {"_id": 0})
