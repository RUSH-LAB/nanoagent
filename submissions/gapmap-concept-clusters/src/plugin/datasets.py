"""The bundled graphs, data/<dataset>/graph.json, read and checked for every tool, and built into the contract
classes the tools return. The checks raise here, not in rules.py, which the verifier copies: the verifier
judges the graph the answer key pinned, and never reads these files."""

from __future__ import annotations

import json
from pathlib import Path

from contract import Dataset, Edge
from plugin.rules import graph_problem

DATA = Path(__file__).resolve().parent / "data"


def load(dataset: Dataset) -> tuple[list[str], list[dict]]:
    """A dataset's concepts and its edges ({a, b, score}), as stored, each checked: a malformed file, a
    concept not normalized, repeated or out of order, an edge naming an unknown concept, a score outside 0
    to 100 or edges out of order raises."""
    graph = json.loads((DATA / dataset.value / "graph.json").read_text(encoding="utf-8"))
    if not isinstance(graph, dict) or set(graph) != {"concepts", "edges"}:
        raise TypeError(f"{dataset.value}/graph.json must be {{concepts, edges}}")
    concepts, edges = graph["concepts"], graph["edges"]
    if not isinstance(concepts, list) or not isinstance(edges, list):
        raise TypeError(f"{dataset.value}/graph.json: concepts and edges must be lists")
    if not all(isinstance(edge, dict) and set(edge) == {"a", "b", "score"} for edge in edges):
        raise TypeError(f"{dataset.value}/graph.json: every edge must be {{a, b, score}}")
    problem = graph_problem(concepts, edges)
    if problem:
        raise ValueError(f"the {dataset.value} graph: {problem}")
    return concepts, edges


def edge_list(edges: list[dict]) -> list[Edge]:
    return [Edge(a=edge["a"], b=edge["b"], score=edge["score"]) for edge in edges]
