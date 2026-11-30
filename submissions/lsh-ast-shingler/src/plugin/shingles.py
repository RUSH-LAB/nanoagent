import ast
from collections import Counter
from pathlib import Path

from contract import Shingle, ShingleInput, ShingleOutput

CONTEXTS = (ast.Load, ast.Store, ast.Del)


def parse(source: str) -> ast.Module:
    try:
        return ast.parse(source)
    except (SyntaxError, ValueError, RecursionError) as error:
        raise ValueError(f"source is not valid Python: {error}") from error


def node_types(tree: ast.AST) -> list[str]:
    names = []
    pending = [tree]
    while pending:
        node = pending.pop()
        if isinstance(node, CONTEXTS):
            continue
        names.append(type(node).__name__)
        pending.extend(reversed(list(ast.iter_child_nodes(node))))
    return names


def count_shingles(names: list[str], k: int) -> Counter:
    return Counter(tuple(names[i : i + k]) for i in range(len(names) - k + 1))


def extract_shingles(given: ShingleInput, workspace: Path) -> ShingleOutput:
    if given.k < 1:
        raise ValueError("k must be at least 1")
    names = node_types(parse(given.source))
    counts = count_shingles(names, given.k)
    return ShingleOutput(
        node_types=names,
        shingles=[Shingle(nodes=list(window), count=n) for window, n in counts.items()],
        total=sum(counts.values()),
        distinct=len(counts),
    )
