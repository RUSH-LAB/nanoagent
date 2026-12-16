"""Use case 004 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer, sheet

VENDORS = sheet("004", "data_vendors_export.csv")
# The budget, vendor limit and needs the prompt states.
EXPECTED = answer(VENDORS, 12000, 2, ['demand', 'freight', 'weather'])


def check(run):
    return check_answer(run, EXPECTED)
