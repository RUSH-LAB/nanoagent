"""Use case 003 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer

# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers, legal approved).
VENDORS = [
    ('Andes Retail Panel', 9000, 8, ['South America'], True),
    ('EuroShelf', 7000, 7, ['Europe'], True),
    ('Sahel Market Watch', 6000, 6, ['Africa'], True),
    ('Pacific Basket', 8000, 9, ['Asia', 'Oceania'], True),
    ('GlobalScan', 12000, 15, ['Europe', 'Africa', 'South America'], False),
]
EXPECTED = answer(VENDORS, 25000, 3, ['Europe', 'Asia', 'Africa', 'South America'])


def check(run):
    return check_answer(run, EXPECTED)
