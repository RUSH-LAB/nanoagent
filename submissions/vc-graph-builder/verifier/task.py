"""build-graph: the submitted graph, and the file it was saved to, against the answer key."""

from .checks import constraint, result, verdict
from .rules import GRAPH_FILE, structure_problems
from .tools import edge_tuple, read_graph


def show(edge):
    return f"{edge[0]} -{edge[1]}-> {edge[2]}"


def verify_task(arguments, output, reference, workspace):
    if reference is None:
        return result(False, "no answer key was pinned")
    expected_nodes = {node.id: (node.kind.value, node.name) for node in reference.nodes}
    expected_edges = {edge_tuple(edge) for edge in reference.edges}
    node_ids = [node.id for node in output.nodes]
    got_nodes = {node.id: (node.kind.value, node.name) for node in output.nodes}
    edge_list = [edge_tuple(edge) for edge in output.edges]
    got_edges = set(edge_list)

    problems = structure_problems(node_ids, edge_list)
    duplicates = [problem for problem in problems if "more than once" in problem]
    dangling = [problem for problem in problems if "names no node" in problem]
    missing_nodes = [node for node in expected_nodes if node not in got_nodes]
    extra_nodes = [node for node in got_nodes if node not in expected_nodes]
    wrong_nodes = [
        f"{node}: expected {expected_nodes[node]}, got {got_nodes[node]}"
        for node in expected_nodes
        if node in got_nodes and got_nodes[node] != expected_nodes[node]
    ]
    missing_edges = sorted(show(edge) for edge in expected_edges - got_edges)
    extra_edges = sorted(show(edge) for edge in got_edges - expected_edges)

    saved, problem = (None, f"path must be {GRAPH_FILE}") if output.path != GRAPH_FILE else read_graph(workspace)
    if not problem:
        saved_nodes = {(node_id, kind, name) for node_id, kind, name in saved[0]}
        submitted = {(node.id, node.kind.value, node.name) for node in output.nodes}
        if saved_nodes != submitted or set(saved[1]) != got_edges:
            problem = f"{GRAPH_FILE} does not hold the submitted graph"

    return verdict([
        constraint("no-duplicates", "every node and edge appears once", not duplicates, [], duplicates,
                   duplicates[0] if duplicates else ""),
        constraint("no-dangling-edges", "every edge joins two nodes of the graph", not dangling, [], dangling,
                   dangling[0] if dangling else ""),
        constraint("no-missing-nodes", "every node the rules give is present", not missing_nodes, [], missing_nodes,
                   f"{len(missing_nodes)} nodes missing: {missing_nodes}"),
        constraint("no-extra-nodes", "no node the rules do not give", not extra_nodes, [], extra_nodes,
                   f"{len(extra_nodes)} unexpected nodes: {extra_nodes}"),
        constraint("nodes-exact", "every node has its kind and name", not wrong_nodes, [], wrong_nodes,
                   wrong_nodes[0] if wrong_nodes else ""),
        constraint("no-missing-edges", "every edge the rules give is present", not missing_edges, [], missing_edges,
                   f"{len(missing_edges)} edges missing, first: {missing_edges[0] if missing_edges else ''}"),
        constraint("no-extra-edges", "no edge the rules do not give", not extra_edges, [], extra_edges,
                   f"{len(extra_edges)} unexpected edges, first: {extra_edges[0] if extra_edges else ''}"),
        constraint("saved-file", f"the graph is saved at {GRAPH_FILE} exactly as submitted", problem is None,
                   GRAPH_FILE, output.path, problem or ""),
    ])
