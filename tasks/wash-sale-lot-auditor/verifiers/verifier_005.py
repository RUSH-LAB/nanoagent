"""Verifier for wash-sale-lot-auditor case 005: the student's trades for seed 901 (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
