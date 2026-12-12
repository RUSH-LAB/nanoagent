"""Use case 003 of sportsbrief-schedule: a postponed game is a cancelled entry on its old date and a new entry at the end of the file."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("003", "lynx-schedule-updated.ics", date(2026, 12, 1), date(2026, 12, 31))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
