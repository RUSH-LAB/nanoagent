"""Use case 002 of financial-covenant-screener: last year's spreads alongside, one borrower missing FY2024 interest and one missing FY2024 debt."""

from covenants import check_screen, expected, from_export

EXPECTED = expected(from_export("002", "covenant_spreads.csv"), "FY2024", "4.00", "2.50")


def check(run):
    return check_screen(run, EXPECTED)
