"""Use case 003 of sz-fefo-allocation: 12 of item GEL-250 shipping 2027-04-01."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("003", "GEL-250", 12, date(2027, 4, 1))


def check(run):
    return check_pick(run, EXPECTED)
