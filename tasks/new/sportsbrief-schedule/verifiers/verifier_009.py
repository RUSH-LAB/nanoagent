"""Use case 009 of sportsbrief-schedule: two three-games-in-three-days weekends, each two back-to-backs."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("009", "pines.ics", date(2026, 12, 1), date(2026, 12, 31))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
