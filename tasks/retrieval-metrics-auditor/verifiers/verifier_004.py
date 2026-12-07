"""Verifier for retrieval-metrics-auditor case 004: the metrics of run-04-full-scan from its per-query output, results.csv
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("004", "results.csv")


def check(run):
    return check_answer(run, EXPECTED)
