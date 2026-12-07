"""Use case 004 of sz-fefo-allocation: 120 of item PEN-3 shipping 2027-06-07."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("004", "PEN-3", 120, date(2027, 6, 7))


def check(run):
    return check_pick(run, EXPECTED)
