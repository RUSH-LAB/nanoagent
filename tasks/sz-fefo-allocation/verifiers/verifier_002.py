"""Use case 002 of sz-fefo-allocation: 30 of item 7731 shipping 2027-02-03."""

from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("002", "7731", 30, date(2027, 2, 3))


def check(run):
    return check_pick(run, EXPECTED)
