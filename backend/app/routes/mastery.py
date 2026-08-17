from fastapi import APIRouter, HTTPException

from app.graph.nodes import mastery_node
from app.state.student_state import get_state, save_state

router = APIRouter(tags=["mastery"])


@router.get("/mastery/{student_id}/{document_id}")
def get_mastery(student_id: str, document_id: str):
    state = get_state(student_id, document_id)
    if not state:
        raise HTTPException(status_code=404, detail="No learning state for this student/document yet")

    recommendation = mastery_node(state)
    save_state(state)

    return {
        "mastery": state.mastery,
        "concept_mastery": state.concept_mastery,
        "weak_concepts": state.weak_concepts,
        "misconceptions": [m for m in state.misconceptions if m.status == "active"],
        "current_concept": state.current_concept,
        "recommendation": recommendation,
    }


@router.get("/students/{student_id}/{document_id}/state")
def get_full_state(student_id: str, document_id: str):
    state = get_state(student_id, document_id)
    if not state:
        raise HTTPException(status_code=404, detail="No learning state for this student/document yet")
    return state
