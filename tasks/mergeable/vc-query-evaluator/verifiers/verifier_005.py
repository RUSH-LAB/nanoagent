"""Verifier for vc-query-evaluator case 005: Matterport's peers by industry, tagged Food and Beverage (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("005", "Matterport", "industry", "Food and Beverage")


def check(run):
    return check_answer(run, EXPECTED)
