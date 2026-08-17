"""LangGraph build + compile.

Two graphs are defined:

1. `ingestion_graph` -- the one-shot Knowledge Architect pipeline that runs once per upload:
   extract -> chunk -> embed -> concepts -> knowledge graph -> done.

2. `tutoring_graph` -- the conceptual per-turn state machine described in the architecture doc
   (tutor -> diagnosis -> [route] -> practice/mastery). It is compiled here as the single source of
   truth for the deterministic routing rules (see graph/edges.py) and can be invoked directly for a
   fully automated run (e.g. tests/demos). Interactive HTTP routes call the same underlying node
   functions turn-by-turn (routes/*.py) because each stage needs to pause for a real student
   response -- LangGraph's `invoke` runs a graph to completion in one shot, which doesn't fit a
   flow that must wait on user input between nodes, so the interactive path reuses the node/edge
   functions directly instead of driving them through `.invoke()`.
"""

from typing import TypedDict

from langgraph.graph import END, StateGraph

from app.agents import knowledge_agent
from app.knowledge import evidence as evidence_store
from app.knowledge import graph as kg
from app.rag import vector_store
from app.rag.chunking import chunk_pages
from app.db import chunks_col
from app.graph.edges import route_after_diagnosis, route_after_practice
from app.graph.nodes import diagnosis_node, mastery_node, practice_node, tutor_node
from app.graph.state_schema import StudentLearningState


# ---------------------------------------------------------------------------
# 1. Ingestion graph (Knowledge Architect, one-shot per upload)
# ---------------------------------------------------------------------------


class IngestionState(TypedDict):
    document_id: str
    pages: list[dict]
    chunks: list[dict]
    concepts: list[dict]
    status: str


def _chunk_and_embed(state: IngestionState) -> IngestionState:
    chunks = chunk_pages(state["document_id"], state["pages"])
    if chunks:
        chunks_col.insert_many(chunks)
        vector_store.add_chunks(state["document_id"], chunks)
    return {**state, "chunks": chunks, "status": "chunked"}


def _extract_concepts(state: IngestionState) -> IngestionState:
    concepts = knowledge_agent.extract_concepts(state["pages"])
    evidence_store.save_concepts(state["document_id"], concepts)
    return {**state, "concepts": concepts, "status": "concepts_extracted"}


def _build_knowledge_graph(state: IngestionState) -> IngestionState:
    g = kg.build_graph(state["concepts"])
    kg.save_graph(state["document_id"], g)
    return {**state, "status": "ready"}


def _build_ingestion_graph():
    graph = StateGraph(IngestionState)
    graph.add_node("chunk_and_embed", _chunk_and_embed)
    graph.add_node("extract_concepts", _extract_concepts)
    graph.add_node("build_knowledge_graph", _build_knowledge_graph)

    graph.set_entry_point("chunk_and_embed")
    graph.add_edge("chunk_and_embed", "extract_concepts")
    graph.add_edge("extract_concepts", "build_knowledge_graph")
    graph.add_edge("build_knowledge_graph", END)
    return graph.compile()


ingestion_graph = _build_ingestion_graph()


def run_ingestion(document_id: str, pages: list[dict]) -> IngestionState:
    initial: IngestionState = {"document_id": document_id, "pages": pages, "chunks": [], "concepts": [], "status": "start"}
    return ingestion_graph.invoke(initial)


# ---------------------------------------------------------------------------
# 2. Tutoring graph (conceptual / automated-run form of the per-turn loop)
# ---------------------------------------------------------------------------


class TutoringState(TypedDict, total=False):
    learner: StudentLearningState
    student_answer: str
    last_output: dict


def _knowledge_step(state: TutoringState) -> TutoringState:
    return state  # ingestion happens once, out-of-band, via run_ingestion()


def _tutor_step(state: TutoringState) -> TutoringState:
    output = tutor_node(state["learner"])
    return {**state, "last_output": output}


def _diagnosis_step(state: TutoringState) -> TutoringState:
    learner = diagnosis_node(state["learner"], state.get("student_answer", ""))
    return {**state, "learner": learner}


def _practice_step(state: TutoringState) -> TutoringState:
    output = practice_node(state["learner"])
    return {**state, "last_output": output}


def _mastery_step(state: TutoringState) -> TutoringState:
    output = mastery_node(state["learner"])
    return {**state, "last_output": output}


def _route_after_diagnosis(state: TutoringState) -> str:
    return route_after_diagnosis(state["learner"])


def _route_after_practice(state: TutoringState) -> str:
    return route_after_practice(state["learner"])


def _build_tutoring_graph():
    graph = StateGraph(TutoringState)
    graph.add_node("knowledge_node", _knowledge_step)
    graph.add_node("tutor_node", _tutor_step)
    graph.add_node("diagnosis_node", _diagnosis_step)
    graph.add_node("practice_node", _practice_step)
    graph.add_node("mastery_node", _mastery_step)

    graph.set_entry_point("knowledge_node")
    graph.add_edge("knowledge_node", "tutor_node")
    graph.add_edge("tutor_node", "diagnosis_node")
    graph.add_conditional_edges(
        "diagnosis_node",
        _route_after_diagnosis,
        {"tutor_node": "tutor_node", "practice_node": "practice_node", "mastery_node": "mastery_node"},
    )
    graph.add_conditional_edges(
        "practice_node",
        _route_after_practice,
        {"diagnosis_node": "diagnosis_node", "mastery_node": "mastery_node"},
    )
    graph.add_edge("mastery_node", END)
    return graph.compile()


tutoring_graph = _build_tutoring_graph()
