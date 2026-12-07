"""Verifier for retrieval-metrics-auditor case 006: the metrics of a AST MinHash-LSH, 16 bands of 8 rows, threshold 0.4, 20 probe queries,
from its per-query output, results.jsonl (metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("006", "results.jsonl")


def check(run):
    return check_answer(run, EXPECTED)
