"""Use case 008 of flight-router: Sydney to Halifax, where the Sydney in Nova Scotia counts too."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Sydney", "Halifax"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
