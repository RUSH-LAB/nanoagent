"""lookup_companies, save_graph and pin_graph calls."""

import json
from pathlib import Path

from .checks import result
from .rules import GRAPH_FILE, MOST_COMPANIES, ids, structure_problems


def slugs_problem(slugs):
    if not 1 <= len(slugs) <= MOST_COMPANIES or len(set(slugs)) != len(slugs):
        return f"give 1 to {MOST_COMPANIES} distinct company slugs"
    return None


def plain_facts(facts):
    return {"slug": facts.slug, "name": facts.name, "batch": facts.batch, "location": facts.location,
            "industries": list(facts.industries)}


def edge_tuple(edge):
    return (edge.source, edge.relation.value, edge.target)


def read_graph(workspace):
    """(the saved graph's node ids with kind and name, its edges), or (None, why it cannot be read)."""
    path = Path(workspace) / GRAPH_FILE
    if not path.is_file():
        return None, f"no {GRAPH_FILE} in the workspace"
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
        nodes = [(node["id"], node["kind"], node["name"]) for node in saved["nodes"]]
        edges = [(edge["source"], edge["relation"], edge["target"]) for edge in saved["edges"]]
    except (ValueError, KeyError, TypeError):
        return None, f"{GRAPH_FILE} is not a saved graph"
    return (nodes, edges), None


class Lookup:
    @staticmethod
    def verify_input(value):
        problem = slugs_problem(value.companies)
        return result(False, problem) if problem else result(True, "input is valid")

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        if [facts.slug for facts in output_value.companies] != list(input_value.companies):
            return result(False, "the companies are not the slugs asked for, in order")
        for facts in output_value.companies:
            own = ids(plain_facts(facts))
            got = {"company_id": facts.company_id, "batch_id": facts.batch_id, "location_id": facts.location_id,
                   "industry_ids": list(facts.industry_ids)}
            if got != own:
                return result(False, f"{facts.slug}: ids {got} do not follow the id rules {own}")
        return result(True, f"{len(output_value.companies)} companies looked up")


class Save:
    @staticmethod
    def verify_input(value):
        problems = structure_problems([node.id for node in value.nodes], [edge_tuple(edge) for edge in value.edges])
        return result(False, problems[0]) if problems else result(True, "input is a graph")

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        if output_value.path != GRAPH_FILE:
            return result(False, f"the graph must be saved at {GRAPH_FILE}")
        saved, problem = read_graph(workspace)
        if problem:
            return result(False, problem)
        given = ([(n.id, n.kind.value, n.name) for n in input_value.nodes], [edge_tuple(e) for e in input_value.edges])
        if saved != given:
            return result(False, f"{GRAPH_FILE} does not hold the graph given")
        if (output_value.node_count, output_value.edge_count) != (len(given[0]), len(given[1])):
            return result(False, "the counts are not the graph's")
        return result(True, "graph saved")


class Pin:
    @staticmethod
    def verify_input(value):
        return Lookup.verify_input(value)

    @staticmethod
    def verify_output(input_value, output_value, workspace):
        nodes = [node.id for node in output_value.nodes]
        edges = [edge_tuple(edge) for edge in output_value.edges]
        problems = structure_problems(nodes, edges)
        if problems:
            return result(False, problems[0])
        companies = [node for node in nodes if node.startswith("company:")]
        if companies != [f"company:{slug}" for slug in input_value.companies]:
            return result(False, "the answer key's companies are not the task's")
        return result(True, f"answer key has {len(nodes)} nodes and {len(edges)} edges")


