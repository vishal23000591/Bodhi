from fastapi import APIRouter
from pydantic import BaseModel

from app.graph.edges import route_after_diagnosis
from app.graph.nodes import diagnosis_node
from app.state.student_state import get_or_create_state, save_state

router = APIRouter(prefix="/diagnosis", tags=["diagnosis"])


class TeachBackRequest(BaseModel):
    student_id: str
    document_id: str
    concept: str
    answer: str


@router.post("/teachback")
def evaluate_teachback(req: TeachBackRequest):
    state = get_or_create_state(req.student_id, req.document_id, req.concept)
    state = diagnosis_node(state, req.answer)

    route = route_after_diagnosis(state)
    state.next_action = {
        "tutor_node": "RETEACH",
        "practice_node": "PRACTICE",
        "mastery_node": "MASTERY",
    }[route]

    save_state(state)

    return {
        "diagnosis": state.last_diagnosis,
        "mastery": state.mastery,
        "misconceptions": [m for m in state.misconceptions if m.status == "active"],
        "next_action": state.next_action,
    }
