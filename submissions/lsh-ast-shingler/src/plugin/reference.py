import ast
from pathlib import Path

from contract import Shingle, ShingleInput, ShingleOutput


def preorder(node, out):
    if isinstance(node, (ast.Load, ast.Store, ast.Del)):
        return
    out.append(node.__class__.__name__)
    for field in node._fields:
        value = getattr(node, field, None)
        if isinstance(value, ast.AST):
            preorder(value, out)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, ast.AST):
                    preorder(item, out)


def reference_shingles(given: ShingleInput, workspace: Path) -> ShingleOutput:
    if given.k < 1:
        raise ValueError("k must be at least 1")
    try:
        tree = ast.parse(given.source)
    except (SyntaxError, ValueError, RecursionError) as error:
        raise ValueError(f"source is not valid Python: {error}") from error
    names = []
    preorder(tree, names)
    seen = {}
    for start in range(max(0, len(names) - given.k + 1)):
        window = tuple(names[start : start + given.k])
        seen[window] = seen.get(window, 0) + 1
    return ShingleOutput(
        node_types=names,
        shingles=[Shingle(nodes=list(window), count=n) for window, n in seen.items()],
        total=sum(seen.values()),
        distinct=len(seen),
    )
