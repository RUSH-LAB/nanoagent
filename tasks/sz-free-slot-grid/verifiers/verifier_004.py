"""Verifier for sz-free-slot-grid case 004: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = ('8:30', '18:00')
LENGTH = 90
STEP = 15
BLOCKED = [('9:00', '10:00'), ('11:45', '12:30'), ('13:15', '13:15'), ('14:00', '15:30'), ('17:00', '17:15')]
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
