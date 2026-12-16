"""Use case 008 of sportsbrief-standings: a sheet kept in the original draw order, with two postponed games carrying their new dates, one of them after the date asked for."""

from standings import answer, check_answer

EXPECTED = answer("008", "2026-11-12")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
