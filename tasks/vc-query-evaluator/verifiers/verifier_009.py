"""Verifier for vc-query-evaluator case 009: Coinbase's peers by industry, tagged Banking and Exchange (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("009", "Coinbase", "industry", "Banking and Exchange")


def check(run):
    return check_answer(run, EXPECTED)
