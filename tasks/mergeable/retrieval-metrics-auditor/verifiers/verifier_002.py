"""Verifier for retrieval-metrics-auditor case 002: the metrics of run-02-lsh-ast-t05 from its per-query output, results.csv
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("002", "results.csv")


def check(run):
    return check_answer(run, EXPECTED)
