"""The bundled YC companies (data/companies.json, read from the directory snapshot) and the graph tools."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from slimconfig import plain_output

from contract import (
    CompanyFacts,
    Edge,
    GraphInput,
    GraphOutput,
    LookupInput,
    LookupOutput,
    Node,
    NodeKind,
    Relation,
    SaveInput,
    SaveOutput,
)
from verifier import rules

DATA = Path(__file__).parent / "data" / "companies.json"


@cache
def directory() -> dict[str, dict]:
    return {company["slug"]: company for company in json.loads(DATA.read_text(encoding="utf-8"))}


def records(slugs: list[str]) -> list[dict]:
    if not 1 <= len(slugs) <= rules.MOST_COMPANIES or len(set(slugs)) != len(slugs):
        raise ValueError(f"give 1 to {rules.MOST_COMPANIES} distinct company slugs")
    unknown = [slug for slug in slugs if slug not in directory()]
    if unknown:
        raise ValueError(f"no company with slug {unknown}; the directory has {sorted(directory())}")
    return [directory()[slug] for slug in slugs]


def lookup_companies(request: LookupInput, workspace: Path) -> LookupOutput:
    return LookupOutput(
        companies=[
            CompanyFacts(
                slug=company["slug"],
                name=company["name"],
                batch=company["batch"],
                location=company["location"],
                industries=list(company["industries"]),
                **rules.ids(company),
            )
            for company in records(request.companies)
        ]
    )


def save_graph(request: SaveInput, workspace: Path) -> SaveOutput:
    problems = rules.structure_problems(
        [node.id for node in request.nodes],
        [(edge.source, edge.relation.value, edge.target) for edge in request.edges],
    )
    if problems:
        raise ValueError("not a graph: " + "; ".join(problems))
    path = workspace / rules.GRAPH_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plain_output(request), indent=1, ensure_ascii=False), encoding="utf-8")
    return SaveOutput(path=rules.GRAPH_FILE, node_count=len(request.nodes), edge_count=len(request.edges))


def pin_graph(task: GraphInput, workspace: Path) -> GraphOutput:
    """The answer key: the graph the rules give for the task's companies."""
    nodes, edges = rules.graph(records(task.companies))
    return GraphOutput(
        nodes=[Node(id=node, kind=NodeKind(kind), name=name) for node, (kind, name) in nodes.items()],
        edges=[Edge(source=source, relation=Relation(relation), target=target) for source, relation, target in edges],
        path=rules.GRAPH_FILE,
    )
