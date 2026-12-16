"""Use case 009 of sportsbrief-standings: a twelve-school conference with two games still to make up, and a later round's results left out."""

from standings import answer, check_answer

EXPECTED = answer("009", "2026-01-16")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
