"""Verifier for retrieval-metrics-auditor case 007: the metrics of a token 3-gram full scan, 18 probe queries,
from its per-query output, results.csv (metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("007", "results.csv")


def check(run):
    return check_answer(run, EXPECTED)
