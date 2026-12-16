"""Verifier for sz-free-slot-grid case 003: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = ('11:00', '15:00')
LENGTH = 25
STEP = 30
BLOCKED = [('10:00', '12:15'), ('13:00', '13:30'), ('13:30', '14:05'), ('14:55', '15:30')]
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
