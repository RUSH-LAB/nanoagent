"""Use case 004 of financial-covenant-screener: negative EBITDA, net interest income, and ratios of exactly 2.345 and 4.345."""

from covenants import check_screen, expected, from_export

EXPECTED = expected(from_export("004", "covenant_spreads_FY2024.csv"), "FY2024", "3.00", "4.00")


def check(run):
    return check_screen(run, EXPECTED)
