"""Verifier for retrieval-metrics-auditor case 005: the metrics of run-05-random from its per-query output, results.jsonl
(metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("005", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
