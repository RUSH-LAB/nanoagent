"""Use case 004 of sz-dependency-timeline: house move."""

from timeline import check as check_answer
from timeline import solve

STEPS = [
    ('Movers', 1, ['Packing', 'Cleaning']),
    ('Boxes', 2, []),
    ('Packing', 5, ['Boxes']),
    ('Keys', 7, []),
    ('Cleaning', 1, ['Keys']),
    ('Internet install', 3, ['Keys']),
    ('Unpacking', 4, ['Movers']),
    ('Desk assembly', 1, ['Movers']),
    ('Working from the new place', 0, ['Internet install', 'Movers', 'Desk assembly']),
]
ASKED = ['Movers', 'Working from the new place']
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
