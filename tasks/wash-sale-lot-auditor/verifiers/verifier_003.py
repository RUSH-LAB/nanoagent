"""Verifier for wash-sale-lot-auditor case 003: the student's trades for seed 58 (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, EXPECTED)
