"""Use case 005 of sz-dependency-timeline: dinner party."""

from timeline import check as check_answer
from timeline import solve

STEPS = [
    ('Brine the chicken', 120, []),
    ('Preheat the oven', 20, []),
    ('Roast the chicken', 75, ['Brine the chicken', 'Preheat the oven']),
    ('Rest the chicken', 15, ['Roast the chicken']),
    ('Carve', 5, ['Rest the chicken']),
    ('Gravy', 10, ['Rest the chicken']),
    ('Peel potatoes', 15, []),
    ('Boil potatoes', 25, ['Peel potatoes']),
    ('Mash potatoes', 10, ['Boil potatoes']),
    ('Set the table', 10, []),
    ('Serve', 0, ['Carve', 'Gravy', 'Mash potatoes', 'Set the table']),
]
ASKED = ['Roast the chicken', 'Gravy', 'Serve']
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
