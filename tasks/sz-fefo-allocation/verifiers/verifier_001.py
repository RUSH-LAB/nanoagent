"""Use case 001 of sz-fefo-allocation: 45 of item 40213 shipping 2027-03-12."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("001", "40213", 45, date(2027, 3, 12))


def check(run):
    return check_pick(run, EXPECTED)
