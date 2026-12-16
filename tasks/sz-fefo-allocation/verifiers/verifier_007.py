from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("007", "21540", 22, date(2027, 3, 2))


def check(run):
    return check_pick(run, EXPECTED)
