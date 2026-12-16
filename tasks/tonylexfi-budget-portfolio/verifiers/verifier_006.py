"""Use case 006 of tonylexfi-budget-portfolio: the best set of vendors under the limits."""

from vendors import answer, check_answer, sheet

VENDORS = sheet("006", "vendor_tracker_export.csv")
# The budget, vendor limit and needs the prompt states.
EXPECTED = answer(VENDORS, 18000, 2, ['hospital admissions', 'pharmacy sales', 'mobility'])


def check(run):
    return check_answer(run, EXPECTED)
