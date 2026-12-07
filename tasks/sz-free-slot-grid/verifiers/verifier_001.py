"""Verifier for sz-free-slot-grid case 001: the open slots and their total (slots.py)."""

from slots import check_answer

EXPECTED = ['09:00-09:45', '11:00-11:45', '11:30-12:15', '12:00-12:45', '12:30-13:15', '13:00-13:45', 'Total: 6']


def check(run):
    return check_answer(run, EXPECTED)
