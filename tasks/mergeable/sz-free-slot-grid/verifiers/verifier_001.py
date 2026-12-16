"""Verifier for sz-free-slot-grid case 001: the open slots and their total (slots.py)."""

from slots import answer, check_answer

# What the message says: the free window, the meeting's minutes, the start-time step and the calendar's entries.
WINDOW = ('9:00', '17:00')
LENGTH = 45
STEP = 30
BLOCKED = [('10:00', '10:30'), ('10:15', '11:00'), ('12:30', '12:30'), ('14:00', '15:00'), ('15:00', '15:30'), ('16:00', '16:30')]
EXPECTED = answer(WINDOW, LENGTH, STEP, BLOCKED)


def check(run):
    return check_answer(run, EXPECTED)
