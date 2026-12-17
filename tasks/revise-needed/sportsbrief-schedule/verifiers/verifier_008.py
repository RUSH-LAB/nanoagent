"""Use case 008 of sportsbrief-schedule: a week with no match, only the bracket announcement."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("008", "ridgemont-owls.ics", date(2026, 11, 23), date(2026, 11, 29))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
