"""The graph rules, as plain values: pure standard library, so both the tools and the sandboxed verifier use them."""

import re

MOST_COMPANIES = 15
GRAPH_FILE = "graphs/graph.json"
SEPARATORS = re.compile(r"[^a-z0-9]+")


def slugify(text):
    """Lowercase, every run of other characters one hyphen: "Travel, Leisure and Tourism" -> travel-leisure-and-tourism."""
    return SEPARATORS.sub("-", text.lower()).strip("-")


def ids(company):
    """A company record's node ids."""
    return {
        "company_id": f"company:{company['slug']}",
        "batch_id": f"batch:{slugify(company['batch'])}",
        "location_id": f"location:{slugify(company['location'])}",
        "industry_ids": [f"industry:{slugify(tag)}" for tag in company["industries"]],
    }


def graph(companies):
    """(nodes, edges) of the companies, in the order given: nodes {id: (kind, name)}, edges a list of
    (source, relation, target), each once."""
    nodes = {}
    edges = []

    def edge(source, relation, target):
        if (source, relation, target) not in edges:
            edges.append((source, relation, target))

    for company in companies:
        own = ids(company)
        nodes[own["company_id"]] = ("Company", company["name"])
        nodes[own["batch_id"]] = ("Batch", company["batch"])
        nodes[own["location_id"]] = ("Location", company["location"])
        edge(own["company_id"], "IN_BATCH", own["batch_id"])
        edge(own["company_id"], "LOCATED_IN", own["location_id"])
        for tag, tag_id in zip(company["industries"], own["industry_ids"]):
            nodes[tag_id] = ("Industry", tag)
            edge(own["company_id"], "IN_INDUSTRY", tag_id)
    for index, first in enumerate(companies):
        for later in companies[index + 1 :]:
            if len(first["industries"]) > 1 and len(later["industries"]) > 1 and first["industries"][1] == later["industries"][1]:
                edge(f"company:{first['slug']}", "COMPETES_WITH", f"company:{later['slug']}")
    return nodes, edges


def structure_problems(nodes, edges):
    """What makes a list of node ids and (source, relation, target) edges not a graph: duplicates and dangling edges."""
    problems = []
    seen = set()
    for node in nodes:
        if node in seen:
            problems.append(f"node {node} appears more than once")
        seen.add(node)
    listed = set()
    for edge in edges:
        if edge in listed:
            problems.append(f"edge {edge[0]} -{edge[1]}-> {edge[2]} appears more than once")
        listed.add(edge)
        for end in (edge[0], edge[2]):
            if end not in seen:
                problems.append(f"edge {edge[0]} -{edge[1]}-> {edge[2]} names no node {end}")
    return problems
