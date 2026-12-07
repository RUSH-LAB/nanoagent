"""What every av-linear-solver verifier checks: the final reply's last <answer> block holds "Solutions: one" and one
"name: value" line per unknown, in the order the request first mentions them, each value exact; or only
"Solutions: none" or "Solutions: many", as SKILL.md states. reduce is the student's solver
(submissions/av-linear-solver/verifier/linear.py): the ranks of A and [A | b] decide the status, and the solution
when there is one."""

import json
import re
from fractions import Fraction
from pathlib import Path

VALUE = re.compile(r"-?(\d+(\.\d+)?|\d+/[1-9]\d*)")


def reduce(matrix, rhs):
    """Rank of A, rank of [A | b], and the solution when the rank is full, by exact Gauss-Jordan elimination."""
    n = len(matrix)
    rows = [[Fraction(v) for v in row] + [Fraction(b)] for row, b in zip(matrix, rhs)]
    rank = 0
    for col in range(n):
        pivot = next((r for r in range(rank, n) if rows[r][col] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        lead = rows[rank][col]
        rows[rank] = [v / lead for v in rows[rank]]
        for r in range(n):
            if r != rank and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
    augmented = rank + sum(1 for row in rows[rank:] if row[-1] != 0)
    solution = [rows[i][-1] for i in range(n)] if rank == n else None
    return rank, augmented, solution


def status(matrix, rhs):
    """one, none or many, and the solution when there is one."""
    rank, augmented, solution = reduce(matrix, rhs)
    return ("one" if solution is not None else "none" if augmented > rank else "many"), solution


def written(value):
    """The value as SKILL.md writes it: a whole number, else a decimal when it ends, else a fraction in lowest terms."""
    if value.denominator == 1:
        return str(value.numerator)
    twos_fives = value.denominator
    for factor in (2, 5):
        while twos_fives % factor == 0:
            twos_fives //= factor
    if twos_fives != 1:
        return f"{value.numerator}/{value.denominator}"
    places = 0
    while (value * 10**places).denominator != 1:
        places += 1
    return f"{value:.{places}f}"


def answer(names, matrix, rhs):
    """EXPECTED: the answer's lines."""
    kind, solution = status(matrix, rhs)
    if kind != "one":
        return [f"Solutions: {kind}"]
    return ["Solutions: one"] + [f"{name}: {written(value)}" for name, value in zip(names, solution)]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def wrong(reason):
    return {"correct": False, "reason": reason}


def check_answer(run, names, matrix, rhs):
    """Whether the status is right and, when there is one solution, each value equals it exactly, in order."""
    lines = answer_lines(run)
    if lines is None:
        return wrong("the final reply has no <answer> ... </answer> block")
    kind, solution = status(matrix, rhs)
    if kind != "one":
        if lines == [f"Solutions: {kind}"]:
            return {"correct": True, "reason": f"the facts allow {'no' if kind == 'none' else kind} solutions, and the answer says so"}
        return wrong(f"the facts allow {'no' if kind == 'none' else kind} solutions, so the answer is only 'Solutions: {kind}', not {lines!r}")
    if lines[0] != "Solutions: one":
        return wrong(f"the first line is {lines[0]!r}, but the facts fix exactly one solution")
    if len(lines) != len(names) + 1:
        return wrong(f"the answer has {len(lines) - 1} value lines, not one for each of {', '.join(names)}")
    for name, value, line in zip(names, solution, lines[1:]):
        found = re.fullmatch(r"([^:]+):\s*(\S+)", line)
        if not found or not VALUE.fullmatch(found[2]):
            return wrong(f"the line {line!r} is not 'name: value' with an exact number")
        if Fraction(found[2]) != value:
            return wrong(f"the line {line!r} gives {found[2]} where {name} is {written(value)}")
    return {"correct": True, "reason": "the one solution, exactly"}
