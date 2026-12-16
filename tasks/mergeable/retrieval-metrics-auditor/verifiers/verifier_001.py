"""Verifier for retrieval-metrics-auditor case 001: the metrics of run-01-lsh-ast-t03 from its per-query output, results.jsonl
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("001", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
