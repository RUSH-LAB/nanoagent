"""Use case 005 of sportsbrief-standings: equal shares won over different games played, a 5-4 record, and later results left out."""

from standings import answer, check_answer

EXPECTED = answer("005", "2027-07-17")  # the case's schedule.csv through the date the prompt names


def check(run):
    return check_answer(run, EXPECTED)
