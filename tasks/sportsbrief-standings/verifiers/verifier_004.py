"""Use case 004 of sportsbrief-standings: postponements leave a team with a negative games-behind figure."""

from standings import answer, check_answer

EXPECTED = answer("004", "2027-03-25")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
