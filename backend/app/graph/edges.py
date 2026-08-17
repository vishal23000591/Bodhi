from app.config import settings
from app.graph.state_schema import StudentLearningState


def route_after_diagnosis(state: StudentLearningState) -> str:
    """Deterministic, not LLM-decided."""
    active_misconceptions = [m for m in state.misconceptions if m.status == "active"]
    if active_misconceptions:
        return "tutor_node"  # reteach with a new strategy
    if state.mastery >= settings.mastery_threshold:
        return "mastery_node"
    return "practice_node"


def route_after_practice(state: StudentLearningState) -> str:
    if state.next_action == "RETEACH":
        return "diagnosis_node"
    return "mastery_node"
