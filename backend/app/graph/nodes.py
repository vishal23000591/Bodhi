"""Node functions wrap agent calls and mutate/return the shared StudentLearningState.

Each node is a plain function of (state, **kwargs) -> state so it can be used both as a LangGraph
node (via orchestrator/learning_orchestrator.py) and called directly from route handlers for the
interactive, multi-turn parts of the flow that require a user response in between (teach-back,
practice answers) -- LangGraph's single-shot graph invocation is used for the one-shot ingestion
pipeline; the turn-by-turn tutoring loop is driven by routes using these same node functions plus
the deterministic routers in graph/edges.py.
"""

from app.agents import diagnosis_agent, mastery_agent, practice_agent, tutor_agent
from app.graph.state_schema import StudentLearningState


def tutor_node(state: StudentLearningState) -> dict:
    weak_points = list(state.weak_concepts)
    strategy = tutor_agent.next_strategy(state.teach_strategy_index)
    result = tutor_agent.teach(state.document_id, state.current_concept, state.language, strategy, weak_points)
    state.teach_strategy_index += 1
    state.touch("teach", {"strategy": strategy, "grounded": result.get("grounded")})
    return result


def diagnosis_node(state: StudentLearningState, student_answer: str) -> StudentLearningState:
    result = diagnosis_agent.diagnose(state.document_id, state.current_concept, state.language, student_answer)
    state.last_teach_back = student_answer
    state.last_diagnosis = result

    for m in result.misconceptions:
        existing = next((x for x in state.misconceptions if x.concept == m.concept), None)
        if existing:
            existing.belief = m.belief
            existing.confidence = m.confidence
            existing.status = "active"
        else:
            state.misconceptions.append(m)

    state.mastery = max(0.0, min(1.0, state.mastery + result.mastery_delta))
    cm = state.concept_mastery.get(state.current_concept)
    if cm is None:
        from app.graph.state_schema import ConceptMastery

        cm = ConceptMastery(concept=state.current_concept)
        state.concept_mastery[state.current_concept] = cm
    cm.mastery = state.mastery
    cm.evidence_count += 1

    state.weak_concepts = list({*result.partial, *result.missing})

    state.next_action = "RETEACH" if result.misconceptions else ("PRACTICE" if state.mastery < 0.75 else "MASTERY")
    state.touch("diagnosis", {"mastery": state.mastery, "misconceptions": [m.concept for m in result.misconceptions]})
    return state


def practice_node(state: StudentLearningState) -> dict:
    misconceptions = [m.belief for m in state.misconceptions if m.status == "active"]
    result = practice_agent.generate_practice(
        state.document_id, state.current_concept, state.language, misconceptions, state.difficulty
    )
    state.touch("practice_generated", {"difficulty": state.difficulty})
    return result


def mastery_node(state: StudentLearningState) -> dict:
    recommendation = mastery_agent.recommend_next(state, state.document_id)
    state.touch("mastery_check", recommendation)
    return recommendation
