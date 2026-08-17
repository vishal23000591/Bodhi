from langchain_text_splitters import RecursiveCharacterTextSplitter

_splitter = RecursiveCharacterTextSplitter(
    chunk_size=900,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def chunk_pages(document_id: str, pages: list[dict]) -> list[dict]:
    """pages: [{page, text}] -> chunks: [{chunk_id, document_id, page, text}]"""
    chunks: list[dict] = []
    idx = 0
    for page in pages:
        for piece in _splitter.split_text(page["text"]):
            piece = piece.strip()
            if not piece:
                continue
            idx += 1
            chunks.append(
                {
                    "chunk_id": f"{document_id}_chunk_{idx:04d}",
                    "document_id": document_id,
                    "page": page["page"],
                    "section": "",
                    "text": piece,
                }
            )
    return chunks
