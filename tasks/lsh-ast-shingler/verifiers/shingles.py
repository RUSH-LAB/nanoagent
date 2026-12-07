"""The student's AST shingling (src/plugin/shingles.py: node_types and count_shingles), the case's shingles.csv
written from it, and the check of the shingles.csv the agent leaves."""

import ast
import csv
import io
from collections import Counter
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CONTEXTS = (ast.Load, ast.Store, ast.Del)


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


def expected(case, name, k):
    """{"shingles.csv": its text}: a shingle,count header, then each distinct shingle in order of first occurrence."""
    counts = count_shingles(node_types(ast.parse((CASES / case / name).read_text(encoding="utf-8"))), k)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["shingle", "count"])
    writer.writerows([" ".join(window), count] for window, count in counts.items())
    return {"shingles.csv": out.getvalue()}


def check_file(run, expected_files):
    """shingles.csv must hold exactly EXPECTED's rows, in its order."""
    path = Path(run) / "workspace/shingles.csv"
    if not path.is_file():
        return {"correct": False, "reason": "shingles.csv is missing from the working folder"}
    text = path.read_text(encoding="utf-8")
    got = [line for line in text.splitlines() if line.strip()]
    want = expected_files["shingles.csv"].splitlines()
    for index, (line, right) in enumerate(zip(got, want)):
        if next(csv.reader([line])) != next(csv.reader([right])):
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {right!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"shingles.csv has {len(got)} lines, expected {len(want)}"}
    return {"correct": True, "reason": "every shingle and count matches, in order"}
