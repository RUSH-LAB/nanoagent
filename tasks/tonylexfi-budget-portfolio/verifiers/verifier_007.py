"""Use case 007 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer, sheet

VENDORS = sheet("007", "marketing_data_vendors.csv")
# The budget, vendor limit and needs the prompt states.
EXPECTED = answer(VENDORS, 12000, 3, ['search', 'social', 'email'])


def check(run):
    return check_answer(run, EXPECTED)
