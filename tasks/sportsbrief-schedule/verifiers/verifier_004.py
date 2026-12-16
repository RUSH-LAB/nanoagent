"""Use case 004 of sportsbrief-schedule: a range of dates across the new year that cuts a road trip at each end and leaves out a back-to-back on its last day."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("004", "lynx.ics", date(2026, 12, 26), date(2027, 1, 10))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
