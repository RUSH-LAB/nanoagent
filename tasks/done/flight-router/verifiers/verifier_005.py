"""Use case 005 of flight-router: Melbourne in Australia to Atlanta."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Melbourne, Australia", "Atlanta"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
