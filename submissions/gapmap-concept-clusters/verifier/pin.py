"""pin_clusters, the answer key: its input, and the graph it pins, checked by hand. The expected output it
carries is never trusted: it must equal the rules applied to the pinned concepts and edges."""

from .checks import input_problem, plain_clusters, plain_edges, result
from .rules import clusters, graph_problem, threshold_problem


def verify_input(value):
    problem = input_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def pin_problem(arguments, pin):
    """What is wrong with the answer key for the task ``arguments``, or None: the task's dataset and
    threshold, a well-formed graph, and an expected output equal to the rules' on it."""
    if pin.dataset != arguments.dataset or pin.threshold != arguments.threshold:
        return (
            f"the answer key is for dataset {pin.dataset.value} at threshold {pin.threshold!r}, not "
            f"{arguments.dataset.value} at {arguments.threshold!r}"
        )
    problem = threshold_problem(pin.threshold) or graph_problem(list(pin.concepts), plain_edges(pin.edges))
    if problem:
        return f"the pinned graph is malformed: {problem}"
    expected = pin.expected
    if expected.dataset != pin.dataset or expected.threshold != pin.threshold:
        return "the answer key's expected output echoes another dataset or threshold"
    if plain_clusters(expected.clusters) != clusters(list(pin.concepts), plain_edges(pin.edges), pin.threshold):
        return "the answer key's expected output disagrees with the rules applied to its own graph"
    return None


def verify_output(input_value, output_value, workspace):
    problem = pin_problem(input_value, output_value)
    if problem:
        return result(False, problem)
    return result(True, "the answer key is pinned", concepts=len(output_value.concepts), clusters=len(output_value.expected.clusters))
