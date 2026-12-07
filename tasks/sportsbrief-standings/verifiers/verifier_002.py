"""Use case 002 of sportsbrief-standings: the student's 2025 season part-way through."""

from standings import answer, check_answer

EXPECTED = answer("002", "2025-10-28")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
