from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("008", "81364", 80, date(2027, 5, 6))


def check(run):
    return check_pick(run, EXPECTED)
