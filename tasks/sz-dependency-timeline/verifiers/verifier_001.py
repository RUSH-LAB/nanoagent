"""Use case 001 of sz-dependency-timeline: kitchen remodel."""

from timeline import check as check_answer
from timeline import solve

STEPS = [
    ('Demo', 3, []),
    ('Plumbing rough-in', 2, ['Demo']),
    ('Electrical rough-in', 3, ['Demo']),
    ('Inspection', 1, ['Plumbing rough-in', 'Electrical rough-in']),
    ('Drywall', 4, ['Inspection']),
    ('Cabinets', 2, ['Drywall']),
    ('Countertop templating', 1, ['Cabinets']),
    ('Countertop fabrication', 8, ['Countertop templating']),
    ('Countertop install', 1, ['Countertop fabrication']),
    ('Appliance delivery', 25, []),
    ('Appliance install', 1, ['Countertop install', 'Appliance delivery']),
]
ASKED = ['Drywall', 'Appliance install']
EXPECTED = solve(STEPS, ASKED)


def check(run):
    return check_answer(run, EXPECTED)
