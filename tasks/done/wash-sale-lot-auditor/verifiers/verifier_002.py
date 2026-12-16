"""Verifier for wash-sale-lot-auditor case 002: the student's trades for seed 4 (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, EXPECTED)
