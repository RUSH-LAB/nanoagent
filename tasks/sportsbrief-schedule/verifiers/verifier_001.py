"""Use case 001 of sportsbrief-schedule: a typical month: fifteen games, three back-to-backs, a four-game trip and a four-game homestand."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("001", "Harbor_Lynx_2026-27.ics", date(2026, 11, 1), date(2026, 11, 30))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
