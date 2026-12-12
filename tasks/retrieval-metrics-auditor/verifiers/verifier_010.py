"""Verifier for retrieval-metrics-auditor case 010: the metrics of a TF-IDF over problem statements, no floor, 12 probe queries,
from its per-query output, results.jsonl (metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("010", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
