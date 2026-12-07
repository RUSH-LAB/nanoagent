"""Use case 001 of sportsbrief-standings: the student's 2026 season: ties on record and point differential broken by name."""

from standings import answer, check_answer

EXPECTED = answer("001", "2026-10-26")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
