from fastapi import APIRouter
from pydantic import BaseModel

from app.agents import tutor_agent
from app.graph.nodes import tutor_node
from app.state.student_state import get_or_create_state, save_state

router = APIRouter(prefix="/tutor", tags=["tutor"])


class TeachRequest(BaseModel):
    student_id: str
    document_id: str
    concept: str
    language: str = "ta"
    reteach: bool = False


class AskRequest(BaseModel):
    student_id: str
    document_id: str
    concept: str
    question: str
    language: str = "ta"


@router.post("/teach")
def teach(req: TeachRequest):
    state = get_or_create_state(req.student_id, req.document_id, req.concept)
    if state.current_concept != req.concept:
        state.current_concept = req.concept
        state.teach_strategy_index = 0
    state.language = req.language

    result = tutor_node(state)
    save_state(state)
    return result


@router.post("/ask")
def ask(req: AskRequest):
    state = get_or_create_state(req.student_id, req.document_id, req.concept)
    result = tutor_agent.ask(req.document_id, req.concept, req.question, req.language)
    state.touch("ask", {"question": req.question, "grounded": result.get("grounded")})
    save_state(state)
    return result
