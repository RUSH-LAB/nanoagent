"""Use case 007 of sportsbrief-schedule: a month with home matches only, in a time zone ten hours behind UTC, and a home match on January 31."""

from datetime import date

from schedule import answer, check_answer

EXPECTED = answer("007", "islanders_mvb_2027.ics", date(2027, 2, 1), date(2027, 2, 28))  # the stretch the message asks about, both ends included


def check(run):
    return check_answer(run, EXPECTED)
