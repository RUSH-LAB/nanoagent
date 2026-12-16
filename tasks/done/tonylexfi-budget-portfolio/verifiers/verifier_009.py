"""Use case 009 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer, sheet

VENDORS = sheet("009", "energy_desk_vendor_evaluation.csv")
# The budget, vendor limit and needs the prompt states.
EXPECTED = answer(VENDORS, 40000, 4, ['power prices', 'gas prices', 'weather', 'outages', 'emissions'])


def check(run):
    return check_answer(run, EXPECTED)
