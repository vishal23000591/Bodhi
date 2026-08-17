from fastapi import APIRouter, File, HTTPException, UploadFile

from app.db import documents_col
from app.knowledge import evidence as evidence_store
from app.knowledge import graph as kg
from app.orchestrator.learning_orchestrator import run_ingestion
from app.services import document_service

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), title: str = "", language: str = "ta"):
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    document_id = document_service.new_document_id()
    pages = document_service.extract_pages(file.filename, file.content_type, file_bytes)
    if not pages:
        raise HTTPException(status_code=422, detail="Could not extract any text from this file")

    documents_col.insert_one(
        {
            "document_id": document_id,
            "title": title or file.filename,
            "filename": file.filename,
            "language": language,
            "pages": len(pages),
            "status": "processing",
        }
    )

    result = run_ingestion(document_id, pages)

    documents_col.update_one(
        {"document_id": document_id},
        {"$set": {"status": "ready", "concept_count": len(result["concepts"])}},
    )

    return {
        "document_id": document_id,
        "status": "ready",
        "pages": len(pages),
        "concepts": len(result["concepts"]),
    }


@router.get("/{document_id}/status")
def get_status(document_id: str):
    doc = documents_col.find_one({"document_id": document_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.get("/{document_id}/topics")
def get_topics(document_id: str):
    doc = documents_col.find_one({"document_id": document_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    concepts = evidence_store.list_concepts(document_id)
    g = kg.load_graph(document_id)
    order = kg.learning_path(g) if g is not None else [c["name"] for c in concepts]

    by_name = {c["name"]: c for c in concepts}
    ordered_concepts = [by_name[name] for name in order if name in by_name]
    for c in concepts:
        if c["name"] not in order:
            ordered_concepts.append(c)

    return {"document": doc, "topics": ordered_concepts}
