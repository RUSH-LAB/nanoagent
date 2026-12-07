"""Verifier for vc-query-evaluator case 008: Algolia's peers by industry, tagged Engineering, Product and Design (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("008", "Algolia", "industry", "Engineering, Product and Design")


def check(run):
    return check_answer(run, EXPECTED)
