import networkx as nx

from app.config import settings
from app.graph.state_schema import StudentLearningState
from app.knowledge import graph as kg


def recommend_next(state: StudentLearningState, document_id: str) -> dict:
    """Looks at mastery, prerequisites, and recent performance to decide the next step."""
    g = kg.load_graph(document_id)

    if g is not None and state.current_concept in g:
        prereqs = kg.get_prerequisites(g, state.current_concept)
        for prereq in prereqs:
            prereq_mastery = state.concept_mastery.get(prereq)
            if prereq_mastery and prereq_mastery.mastery < 0.5:
                return {
                    "action": "REPAIR_PREREQUISITE",
                    "next_concept": prereq,
                    "reason": f"Prerequisite '{prereq}' is weak ({prereq_mastery.mastery:.0%}); revisit before continuing.",
                }

    if state.mastery < settings.mastery_threshold:
        return {
            "action": "CONTINUE_CURRENT",
            "next_concept": state.current_concept,
            "reason": "Mastery threshold not yet reached for this concept.",
        }

    next_concept = None
    if g is not None:
        try:
            path = kg.learning_path(g)
            if state.current_concept in path:
                pos = path.index(state.current_concept)
                if pos + 1 < len(path):
                    next_concept = path[pos + 1]
        except nx.NetworkXError:
            next_concept = None

    if next_concept:
        return {
            "action": "NEXT_CONCEPT",
            "next_concept": next_concept,
            "reason": f"'{state.current_concept}' mastered ({state.mastery:.0%}). Moving to next concept in the learning path.",
        }

    return {
        "action": "COMPLETE",
        "next_concept": None,
        "reason": f"'{state.current_concept}' mastered ({state.mastery:.0%}). No further concepts detected in this document.",
    }
