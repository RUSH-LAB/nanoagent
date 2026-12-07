"""Verifier for retrieval-metrics-auditor case 009: the metrics of a AST MinHash-LSH, 32 bands of 4 rows, threshold 0.2, 16 probe queries,
from its per-query output, results.csv (metrics.py)."""

from metrics import answer, check_answer

EXPECTED = answer("009", "results.csv")


def check(run):
    return check_answer(run, EXPECTED)
