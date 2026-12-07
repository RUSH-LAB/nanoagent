"""Verifier for vc-query-evaluator case 001: Instacart's peers by batch (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("001", "Instacart", "batch", "")


def check(run):
    return check_answer(run, EXPECTED)
