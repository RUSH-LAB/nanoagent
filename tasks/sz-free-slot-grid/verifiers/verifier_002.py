"""Verifier for sz-free-slot-grid case 002: the open slots and their total (slots.py)."""

from slots import check_answer

EXPECTED = ['14:10-14:50', '15:30-16:10', '16:50-17:30', 'Total: 3']


def check(run):
    return check_answer(run, EXPECTED)
