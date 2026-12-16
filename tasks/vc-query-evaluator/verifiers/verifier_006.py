"""Verifier for vc-query-evaluator case 006: Lucira Health's peers by location (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("006", "Lucira Health", "location", "")


def check(run):
    return check_answer(run, EXPECTED)
