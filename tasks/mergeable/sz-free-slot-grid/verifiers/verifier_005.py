"""Verifier for sz-free-slot-grid case 005: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = ('8:40', '18:00')
LENGTH = 50
STEP = 30
BLOCKED = [('9:00', '10:30'), ('11:10', '12:00'), ('12:00', '12:20'), ('15:15', '17:00')]
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
