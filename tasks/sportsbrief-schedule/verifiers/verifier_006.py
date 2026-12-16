"""Use case 006 of sportsbrief-schedule: night games on October 31 and November 30 whose UTC dates fall in the next month."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("006", "PortAlderPines_2026-27.ics", date(2026, 11, 1), date(2026, 11, 30))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
