"""Verifier for sz-free-slot-grid case 002: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = ('13:10', '17:30')
LENGTH = 40
STEP = 20
BLOCKED = [('13:30', '14:10'), ('14:50', '15:30'), ('16:10', '16:50')]
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
