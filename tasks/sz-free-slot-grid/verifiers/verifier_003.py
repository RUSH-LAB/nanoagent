"""Verifier for sz-free-slot-grid case 003: the open slots and their total (slots.py)."""

from slots import check_answer

EXPECTED = ['12:30-12:55', '14:30-14:55', 'Total: 2']


def check(run):
    return check_answer(run, EXPECTED)
