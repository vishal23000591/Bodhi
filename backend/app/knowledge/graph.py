import networkx as nx

from app.db import knowledge_graph_col


def build_graph(concepts: list[dict]) -> nx.DiGraph:
    """concepts: [{name, page, evidence, prerequisites[], dependents[], related[], examples[]}]"""
    g = nx.DiGraph()
    for c in concepts:
        g.add_node(c["name"], page=c.get("page"), evidence=c.get("evidence", ""), examples=c.get("examples", []))
    for c in concepts:
        for prereq in c.get("prerequisites", []):
            g.add_edge(prereq, c["name"], relation="prerequisite")
        for related in c.get("related", []):
            if related in g:
                g.add_edge(c["name"], related, relation="related")
    return g


def save_graph(document_id: str, g: nx.DiGraph) -> None:
    data = nx.node_link_data(g, edges="edges")
    knowledge_graph_col.update_one(
        {"document_id": document_id},
        {"$set": {"document_id": document_id, "graph_json": data}},
        upsert=True,
    )


def load_graph(document_id: str) -> nx.DiGraph | None:
    doc = knowledge_graph_col.find_one({"document_id": document_id})
    if not doc:
        return None
    return nx.node_link_graph(doc["graph_json"], edges="edges", directed=True)


def get_prerequisites(g: nx.DiGraph, concept: str) -> list[str]:
    if concept not in g:
        return []
    return [u for u, v, d in g.in_edges(concept, data=True) if d.get("relation") == "prerequisite"]


def learning_path(g: nx.DiGraph) -> list[str]:
    prereq_edges = [(u, v) for u, v, d in g.edges(data=True) if d.get("relation") == "prerequisite"]
    sub = nx.DiGraph()
    sub.add_nodes_from(g.nodes())
    sub.add_edges_from(prereq_edges)
    try:
        return list(nx.topological_sort(sub))
    except nx.NetworkXUnfeasible:
        return list(g.nodes())
