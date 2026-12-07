"""Verifier for wash-sale-lot-auditor case 001: the student's trades for seed 17 (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, EXPECTED)
