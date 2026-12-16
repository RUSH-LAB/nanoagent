from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("010", "94277", 60, date(2027, 7, 21))


def check(run):
    return check_pick(run, EXPECTED)
