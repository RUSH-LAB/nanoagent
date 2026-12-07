"""Verifier for vc-query-evaluator case 002: Pardes Biosciences's peers by industry (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("002", "Pardes Biosciences", "industry", "")


def check(run):
    return check_answer(run, EXPECTED)
