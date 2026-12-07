"""Checks that no lsh-ast-shingler case is degenerate: each plausible mistake, another way to list the nodes or the
shingles, changes at least one case's shingles.csv. Run from tasks/lsh-ast-shingler/verifiers."""

import ast
import importlib
import sys

sys.path.insert(0, ".")
import shingles  # noqa: E402

CASES = {"001": ("fizzbuzz.py", 3), "002": ("retry.py", 2), "003": ("grades.py", 4), "004": ("stack.py", 1),
         "005": ("temps.py", 3)}
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
right_types, right_count = shingles.node_types, shingles.count_shingles
OPERATORS = (ast.operator, ast.unaryop, ast.cmpop, ast.boolop)


def preorder(children, keep=lambda node: not isinstance(node, shingles.CONTEXTS)):
    def types(tree):
        names, pending = [], [tree]
        while pending:
            node = pending.pop()
            if keep(node):
                names.append(type(node).__name__)
            pending.extend(reversed(children(node)))
        return names
    return types


def source_order(node):
    """Children as they are written in the text, not in field order."""
    children = list(ast.iter_child_nodes(node))
    placed = [child for child in children if hasattr(child, "lineno")]
    if len(placed) != len(children):
        return children
    return sorted(children, key=lambda child: (child.lineno, child.col_offset))


def interleaved(node):
    if isinstance(node, ast.Dict):
        return [part for pair in zip(node.keys, node.values) for part in pair]
    return list(ast.iter_child_nodes(node))


def breadth_first(tree):
    return [type(node).__name__ for node in ast.walk(tree) if not isinstance(node, shingles.CONTEXTS)]


def mistake(name, types=right_types, order=None):
    shingles.node_types = types
    if order:
        shingles.count_shingles = lambda names, k: dict(sorted(right_count(names, k).items(), key=order))
    changed = [case for case, (file, k) in CASES.items() if shingles.expected(case, file, k) != MODULES[case].EXPECTED]
    shingles.node_types, shingles.count_shingles = right_types, right_count
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(shingles.expected(case, *CASES[case]) == MODULES[case].EXPECTED for case in CASES)
children = lambda node: list(ast.iter_child_nodes(node))  # noqa: E731
results = [
    mistake("Load, Store and Del kept", preorder(children, keep=lambda node: True)),
    mistake("operator nodes left out", preorder(children, keep=lambda node: not isinstance(node, (*shingles.CONTEXTS, *OPERATORS)))),
    mistake("helper nodes (arguments, arg, alias, keyword, comprehension) left out", preorder(children, keep=lambda node: not isinstance(node, (*shingles.CONTEXTS, ast.arguments, ast.arg, ast.alias, ast.keyword, ast.comprehension)))),
    mistake("children in source order", preorder(source_order)),
    mistake("a dict's keys and values interleaved", preorder(interleaved)),
    mistake("breadth-first order", breadth_first),
    mistake("shingles sorted by count", order=lambda item: -item[1]),
    mistake("shingles sorted alphabetically", order=lambda item: item[0]),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
