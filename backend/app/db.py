from pymongo import MongoClient
from pymongo.server_api import ServerApi

from app.config import settings

_client = MongoClient(settings.mongodb_uri, server_api=ServerApi("1"))
db = _client[settings.mongodb_db_name]

documents_col = db["documents"]
chunks_col = db["document_chunks"]
concepts_col = db["concepts"]
knowledge_graph_col = db["knowledge_graph"]
student_state_col = db["student_state"]
practice_col = db["practice_questions"]


def ensure_indexes() -> None:
    chunks_col.create_index("document_id")
    concepts_col.create_index("document_id")
    knowledge_graph_col.create_index("document_id", unique=True)
    student_state_col.create_index([("student_id", 1), ("document_id", 1)], unique=True)
    practice_col.create_index([("student_id", 1), ("document_id", 1), ("concept", 1)])
