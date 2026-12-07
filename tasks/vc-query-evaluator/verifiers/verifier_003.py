"""Verifier for vc-query-evaluator case 003: Amplitude's peers by industry, tagged Analytics (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("003", "Amplitude", "industry", "Analytics")


def check(run):
    return check_answer(run, EXPECTED)
