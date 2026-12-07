"""Use case 005 of sz-fefo-allocation: 64 of item OJ-1L shipping 2027-01-15."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("005", "OJ-1L", 64, date(2027, 1, 15))


def check(run):
    return check_pick(run, EXPECTED)
