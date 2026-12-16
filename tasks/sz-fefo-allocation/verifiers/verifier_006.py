from datetime import date

from stock import check_pick, pick_lines

EXPECTED = pick_lines("006", "47031", 48, date(2027, 2, 12))


def check(run):
    return check_pick(run, EXPECTED)
