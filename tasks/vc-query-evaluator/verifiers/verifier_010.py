"""Verifier for vc-query-evaluator case 010: Benchling's peers by industry (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("010", "Benchling", "industry", "")


def check(run):
    return check_answer(run, EXPECTED)
