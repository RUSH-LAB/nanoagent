"""Use case 005 of financial-covenant-screener: balance sheets in millions and income statements in thousands."""

from covenants import check_screen, expected, from_export

EXPECTED = expected(from_export("005", "covenant_spreads_FY2024.csv"), "FY2024", "3.25", "3.50")


def check(run):
    return check_screen(run, EXPECTED)
