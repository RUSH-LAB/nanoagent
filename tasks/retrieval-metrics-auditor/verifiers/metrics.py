"""What every retrieval-metrics-auditor verifier checks: the final reply's last <answer> block holds the run's nine
metrics, as SKILL.md states. The rules are the student's (submissions/retrieval-metrics-auditor/src/plugin/runs.py,
metrics), at k = 5, read from the case's per-query output (results.jsonl or results.csv)."""

import csv
import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
K = 5


def read(case, name):
    """Each query: {query_id, retrieved (best first), relevant, latency_ms}."""
    path = FILES / case / name
    if name.endswith(".jsonl"):
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    with open(path, newline="", encoding="utf-8") as handle:
        return [{"query_id": row["query_id"], "retrieved": row["retrieved"].split(), "relevant": row["relevant"].split(),
                 "latency_ms": float(row["latency_ms"])} for row in csv.DictReader(handle)]


def answer(case, name):
    """EXPECTED: the nine lines, rates exact and rounded half up to 4 decimals, latencies as written."""
    rows = read(case, name)
    evaluated = [row for row in rows if row["relevant"]]
    recalls, precisions, ranks, hits = [], [], [], 0
    for row in evaluated:
        top, relevant = row["retrieved"][:K], set(row["relevant"])
        found = len(set(top) & relevant)
        recalls.append(Fraction(found, len(relevant)))
        precisions.append(Fraction(found, K))
        rank = next((i for i, example in enumerate(top, 1) if example in relevant), None)
        ranks.append(Fraction(1, rank) if rank else Fraction(0))
        hits += rank is not None

    def rate(exact):
        """An exact rate rounded half up to 4 decimals, written with all 4."""
        return str((Decimal(exact.numerator) / Decimal(exact.denominator)).quantize(Decimal("0.0001"), ROUND_HALF_UP))

    def mean(values):
        return rate(sum(values) / len(values)) if values else rate(Fraction(0))

    latencies = sorted(row["latency_ms"] for row in rows)

    def nearest_rank(percentile):
        return latencies[max(1, math.ceil(percentile / 100 * len(latencies))) - 1]

    return [f"Queries: {len(rows)}", f"Evaluated: {len(evaluated)}", f"Recall@5: {mean(recalls)}",
            f"Precision@5: {mean(precisions)}", f"MRR: {mean(ranks)}",
            f"Hit rate: {rate(Fraction(hits, len(evaluated)) if evaluated else Fraction(0))}",
            f"Empty rate: {rate(Fraction(sum(1 for row in rows if not row['retrieved']), len(rows)))}",
            f"Latency p50 ms: {nearest_rank(50)}", f"Latency p95 ms: {nearest_rank(95)}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def value(line):
    """(label, number) of a "<label>: <number>" line, or None."""
    label, _, number = line.partition(":")
    try:
        return label.strip().casefold(), float(number)
    except ValueError:
        return None


def check_answer(run, expected):
    """Whether each line has its label and value: counts and latencies exactly, rates to 4 decimals."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}: {lines!r}"}
    for got, right in zip(lines, expected):
        have, want = value(got), value(right)
        if have is None or have[0] != want[0] or abs(have[1] - want[1]) > 1e-9:
            return {"correct": False, "reason": f"{got!r} should be {right!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
