"""Verifier for vc-query-evaluator case 007: Checkr's peers by batch, tagged Industrials (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("007", "Checkr", "batch", "Industrials")


def check(run):
    return check_answer(run, EXPECTED)
