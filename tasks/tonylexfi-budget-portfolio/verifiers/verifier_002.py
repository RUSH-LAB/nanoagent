"""Use case 002 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer, sheet

VENDORS = sheet("002", "vendor_shortlist.csv")
# The budget, vendor limit and needs the prompt states.
EXPECTED = answer(VENDORS, 15000, 3, ['demand', 'labor', 'freight', 'prices'])


def check(run):
    return check_answer(run, EXPECTED)
