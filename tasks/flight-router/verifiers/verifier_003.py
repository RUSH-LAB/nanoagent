"""Use case 003 of flight-router: Birmingham in England to Paris, Texas."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Birmingham, United Kingdom", "Paris, United States"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
