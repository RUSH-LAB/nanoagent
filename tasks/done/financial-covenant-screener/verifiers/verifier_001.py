"""Use case 001 of financial-covenant-screener: Harlow exactly on the leverage limit, Bexley just over it but showing the same 3.50."""

from covenants import check_screen, expected, from_export

EXPECTED = expected(from_export("001", "covenant_spreads_FY2024.csv"), "FY2024", "3.50", "3.00")


def check(run):
    return check_screen(run, EXPECTED)
