"""Use case 003 of flight-router: Edinburgh to Newcastle in South Africa, whose airport no flight reaches."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Edinburgh", "Newcastle, South Africa"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
