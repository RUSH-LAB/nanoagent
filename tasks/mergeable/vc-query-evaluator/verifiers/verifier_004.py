"""Verifier for vc-query-evaluator case 004: Twitch's peers by location, tagged Fintech (peers.py)."""

from peers import answer, check_answer

EXPECTED = answer("004", "Twitch", "location", "Fintech")


def check(run):
    return check_answer(run, EXPECTED)
