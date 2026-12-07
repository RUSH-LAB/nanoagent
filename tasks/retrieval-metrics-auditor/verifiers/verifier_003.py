"""Verifier for retrieval-metrics-auditor case 003: the metrics of run-03-lsh-token-t03 from its per-query output, results.jsonl
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("003", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
