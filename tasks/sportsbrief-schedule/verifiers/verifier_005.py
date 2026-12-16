"""Use case 005 of sportsbrief-schedule: the whole calendar, which also holds a fan fest, a ticket sale, a watch party and the all-star weekend."""

from schedule import answer, check_answer

EXPECTED = answer("005", "rattlers-2027.ics")  # the whole calendar


def check(run):
    return check_answer(run, EXPECTED)
