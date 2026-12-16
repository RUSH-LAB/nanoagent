"""Use case 003 of sz-dependency-timeline: wedding planning."""

from timeline import check as check_answer
from timeline import solve

STEPS = [
    ('Book the venue', 3, []),
    ('Design invitations', 2, ['Book the venue']),
    ('Print invitations', 1, ['Design invitations']),
    ('RSVP window', 6, ['Print invitations']),
    ('Book the caterer', 2, ['Book the venue']),
    ('Menu tasting', 1, ['Book the caterer']),
    ('Final headcount', 1, ['RSVP window', 'Menu tasting']),
    ('Seating chart', 1, ['Final headcount']),
    ('Dress', 16, []),
]
ASKED = ['Final headcount', 'Seating chart']
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
