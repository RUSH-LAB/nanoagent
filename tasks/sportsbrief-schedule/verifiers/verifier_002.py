"""Use case 002 of sportsbrief-schedule: Friday night and Saturday afternoon matches fall on one UTC date, and a Friday and Sunday pair on consecutive UTC dates."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("002", "owls_volleyball.ics", date(2026, 10, 1), date(2026, 10, 31))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
