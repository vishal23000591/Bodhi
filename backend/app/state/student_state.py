from app.db import student_state_col
from app.graph.state_schema import StudentLearningState


def get_or_create_state(student_id: str, document_id: str, concept: str = "") -> StudentLearningState:
    doc = student_state_col.find_one({"student_id": student_id, "document_id": document_id})
    if doc:
        doc.pop("_id", None)
        state = StudentLearningState(**doc)
        if concept and not state.current_concept:
            state.current_concept = concept
        return state

    state = StudentLearningState(student_id=student_id, document_id=document_id, current_concept=concept)
    save_state(state)
    return state


def save_state(state: StudentLearningState) -> None:
    student_state_col.update_one(
        {"student_id": state.student_id, "document_id": state.document_id},
        {"$set": state.model_dump()},
        upsert=True,
    )


def get_state(student_id: str, document_id: str) -> StudentLearningState | None:
    doc = student_state_col.find_one({"student_id": student_id, "document_id": document_id})
    if not doc:
        return None
    doc.pop("_id", None)
    return StudentLearningState(**doc)
