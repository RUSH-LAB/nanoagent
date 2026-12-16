"""Use case 010 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer

# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers, legal approved).
VENDORS = [
    ('Atlas Footfall', 4000, 7, ['footfall'], True),
    ('Zephyr Card Spend', 6000, 9, ['card spend', 'app usage'], True),
    ('Mosaic Card Data', 3500, 5, ['card spend'], True),
    ('Quill App Metrics', 2500, 4, ['app usage'], True),
    ('Beacon Footfall', 5000, 6, ['footfall', 'app usage'], True),
    ('Orbit Spend Panel', 4500, 7, ['card spend'], False),
]
EXPECTED = answer(VENDORS, 10000, 3, ['footfall', 'card spend', 'app usage'])


def check(run):
    return check_answer(run, EXPECTED)
