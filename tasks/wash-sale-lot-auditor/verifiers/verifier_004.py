"""Verifier for wash-sale-lot-auditor case 004: the student's trades for seed 233 (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("004")


def check(run):
    return check_answer(run, EXPECTED)
