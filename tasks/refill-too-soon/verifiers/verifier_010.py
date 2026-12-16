"""Use case 010 of refill-too-soon: a 28-day fill that starts on February 1 of a leap year is due on February 29."""

from refill import answer, check_answer

EXPECTED = answer("010")


def check(run):
    return check_answer(run, EXPECTED)
