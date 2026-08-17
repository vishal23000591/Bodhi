import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions

from app.config import settings

_client = chromadb.PersistentClient(
    path=settings.chroma_persist_dir,
    settings=ChromaSettings(anonymized_telemetry=False),
)
_embedder = embedding_functions.DefaultEmbeddingFunction()


def _collection(document_id: str):
    return _client.get_or_create_collection(
        name=f"doc_{document_id}",
        embedding_function=_embedder,
    )


def add_chunks(document_id: str, chunks: list[dict]) -> None:
    if not chunks:
        return
    col = _collection(document_id)
    col.add(
        ids=[c["chunk_id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[
            {"chunk_id": c["chunk_id"], "page": c["page"], "section": c.get("section", ""), "document_id": document_id}
            for c in chunks
        ],
    )


def query(document_id: str, question: str, top_k: int = 5) -> list[dict]:
    col = _collection(document_id)
    if col.count() == 0:
        return []
    results = col.query(query_texts=[question], n_results=min(top_k, col.count()))
    out = []
    ids = results.get("ids", [[]])[0]
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]
    for i in range(len(ids)):
        distance = dists[i] if i < len(dists) else 1.0
        similarity = max(0.0, 1.0 - distance / 2.0)
        out.append(
            {
                "chunk_id": ids[i],
                "text": docs[i],
                "page": metas[i].get("page"),
                "section": metas[i].get("section", ""),
                "similarity": similarity,
            }
        )
    return out
