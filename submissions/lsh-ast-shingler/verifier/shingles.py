from collections import Counter

from .checks import result

LARGEST_K = 50
CONTEXTS = ("Load", "Store", "Del")


def verify_input(value):
    if not value.source.strip():
        return result(False, "source must not be blank")
    if not 1 <= value.k <= LARGEST_K:
        return result(False, f"k must be between 1 and {LARGEST_K}")
    return result(True, "input accepted")


def windows(names, k):
    return Counter(tuple(names[i : i + k]) for i in range(len(names) - k + 1))


def verify_output(input_value, output_value, workspace):
    names = output_value.node_types
    k = input_value.k
    if not names or names[0] != "Module":
        return result(False, "node_types must start with Module")
    for name in names:
        if not name.isidentifier():
            return result(False, f"{name!r} is not an AST node type name")
        if name in CONTEXTS:
            return result(False, f"{name} is an expression context, not a structural node")
    expected = windows(names, k)
    given = [(tuple(item.nodes), item.count) for item in output_value.shingles]
    if len({window for window, _ in given}) != len(given):
        return result(False, "a shingle is listed twice")
    if any(len(window) != k for window, _ in given):
        return result(False, f"every shingle must have exactly {k} node types")
    if dict(given) != dict(expected):
        return result(
            False, "shingle counts do not match the node type sequence", expected=len(expected), given=len(given)
        )
    if [window for window, _ in given] != list(expected):
        return result(False, "shingles must be listed in order of first occurrence")
    total = sum(expected.values())
    if output_value.total != total or total != max(0, len(names) - k + 1):
        return result(False, f"total must be {max(0, len(names) - k + 1)}")
    if output_value.distinct != len(expected):
        return result(False, f"distinct must be {len(expected)}")
    return result(True, "shingles are the exact counts of the node type sequence", total=total, distinct=len(expected))


def verify_task(arguments, output, reference, workspace):
    problem = verify_input(arguments)
    if not problem["valid"]:
        return problem
    judged = verify_output(arguments, output, workspace)
    if not judged["valid"]:
        return judged
    if reference is None:
        return result(False, "no reference answer to compare with")
    if output.node_types != reference.node_types:
        shared = sum(1 for a, b in zip(output.node_types, reference.node_types) if a == b)
        score = shared / max(len(output.node_types), len(reference.node_types))
        return result(
            False,
            "node_types differ from the reference sequence",
            score=score,
            expected=len(reference.node_types),
            given=len(output.node_types),
        )
    return result(True, "matches the reference node type sequence and its shingles", total=output.total)
