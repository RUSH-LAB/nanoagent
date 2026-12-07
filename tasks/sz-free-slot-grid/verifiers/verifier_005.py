"""Verifier for sz-free-slot-grid case 005: the open slots and their total (slots.py)."""

from slots import check_answer

EXPECTED = ['12:40-13:30', '13:10-14:00', '13:40-14:30', '14:10-15:00', '17:10-18:00', 'Total: 5']


def check(run):
    return check_answer(run, EXPECTED)
