"""Verifier for retrieval-metrics-auditor case 008: the metrics of a TF-IDF over problem statements with a 0.35 cosine floor, 25 probe queries,
from its per-query output, results.jsonl (metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("008", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
