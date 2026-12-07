"""Use case 005 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer

# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers, legal approved).
VENDORS = [
    ('Ledgerline', 2500, 6, ['payments'], True),
    ('Crumb Data', 1500, 3, ['web traffic'], True),
    ('Tally Point', 3000, 7, ['payments', 'returns'], True),
    ('ReturnLoop', 2000, 4, ['returns'], True),
    ('Clickstream Co', 2500, 5, ['web traffic'], True),
    ('Bundle Metrics', 4000, 6, ['web traffic', 'returns'], True),
]
EXPECTED = answer(VENDORS, 7500, 3, ['payments', 'web traffic', 'returns'])


def check(run):
    return check_answer(run, EXPECTED)
