"""Use case 002 of sz-dependency-timeline: CI pipeline."""

from timeline import check as check_answer
from timeline import solve

STEPS = [
    ('Checkout', 1, []),
    ('Install dependencies', 4, ['Checkout']),
    ('Lint', 2, ['Install dependencies']),
    ('Type check', 3, ['Install dependencies']),
    ('Unit tests', 6, ['Install dependencies']),
    ('Build', 5, ['Install dependencies']),
    ('Checks passed gate', 0, ['Lint', 'Type check', 'Unit tests']),
    ('Integration tests', 8, ['Build', 'Checks passed gate']),
    ('Package', 2, ['Build']),
    ('Deploy to staging', 3, ['Integration tests', 'Package']),
]
ASKED = ['Integration tests', 'Deploy to staging']
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
