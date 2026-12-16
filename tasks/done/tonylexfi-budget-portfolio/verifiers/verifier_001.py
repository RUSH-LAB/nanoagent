"""Use case 001 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer

# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers, legal approved).
VENDORS = [
    ('Northwind Demand Signals', 6000, 10, ['demand', 'labor'], True),
    ('Pallet Analytics', 4000, 7, ['freight'], True),
    ('Harbor & Rail Data', 5000, 9, ['demand', 'freight'], True),
    ('WageWatch', 3000, 5, ['labor'], True),
    ('Basket Insights', 2000, 4, ['demand'], True),
    ('FreightPulse', 1000, 20, ['labor', 'freight'], False),
    ('CrewMetrics', 4000, 7, ['labor', 'freight'], True),
]
EXPECTED = answer(VENDORS, 10000, 3, ['demand', 'labor', 'freight'])


def check(run):
    return check_answer(run, EXPECTED)
