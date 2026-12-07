"""Verifier for sz-free-slot-grid case 004: the open slots and their total (slots.py)."""

from slots import check_answer

EXPECTED = ['10:00-11:30', '10:15-11:45', '12:30-14:00', '15:30-17:00', 'Total: 4']


def check(run):
    return check_answer(run, EXPECTED)
