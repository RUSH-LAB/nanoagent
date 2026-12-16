"""Use case 010 of sportsbrief-schedule: two three-game road trips tie for the longest, and no homestand is longer than one game."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("010", "pines_schedule_export.ics", date(2027, 1, 1), date(2027, 1, 31))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
