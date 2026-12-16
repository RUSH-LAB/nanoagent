from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("009", "31851", 37, date(2027, 6, 16))


def check(run):
    return check_pick(run, EXPECTED)
