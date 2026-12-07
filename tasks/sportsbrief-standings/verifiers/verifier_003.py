"""Use case 003 of sportsbrief-standings: a team with no games yet is 0-0 and ranks above winless teams with a negative differential."""

from standings import answer, check_answer

EXPECTED = answer("003", "2027-01-26")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
