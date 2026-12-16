"""Use case 008 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer

# The vendors, budget, vendor limit and needs the prompt states: (vendor, annual cost, score, covers, legal approved).
VENDORS = [
    ('MarineGrid', 11500, 16, ['port calls', 'vessel positions', 'cargo manifests'], True),
    ('PortLog', 3000, 6, ['port calls'], True),
    ('AIS Pulse', 4000, 6, ['vessel positions'], True),
    ('Manifest Hub', 5500, 5, ['cargo manifests'], True),
    ('Deckhand Data', 6000, 8, ['port calls', 'vessel positions'], True),
    ('QuayStats', 1000, 4, ['port calls'], True),
]
EXPECTED = answer(VENDORS, 12000, 3, ['port calls', 'vessel positions', 'cargo manifests'])


def check(run):
    return check_answer(run, EXPECTED)
