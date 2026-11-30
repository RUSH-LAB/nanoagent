"""get_graph: a known dataset in; out, its graph: normalized, unique, sorted concepts (at least one), and
edges between known concepts with scores from 0 to 100, sorted by (a, b, score)."""

from .checks import dataset_problem, plain_edges, result
from .rules import graph_problem


def verify_input(value):
    problem = dataset_problem(value.dataset)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    concepts = list(output_value.concepts)
    if not concepts:
        return result(False, "a graph has at least one concept")
    problem = graph_problem(concepts, plain_edges(output_value.edges))
    if problem:
        return result(False, problem)
    return result(True, "the graph is well formed", concepts=len(concepts), edges=len(output_value.edges))
