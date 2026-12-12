"""Use case 007 of sportsbrief-standings: a finished 16-game season, where 13-3, 9-7, 5-11 and 1-15 land exactly on a half and round up."""

from standings import answer, check_answer

EXPECTED = answer("007", "2026-11-10")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
