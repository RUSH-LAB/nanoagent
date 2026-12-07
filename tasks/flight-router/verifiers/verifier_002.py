"""Use case 002 of flight-router: Isiro to Bunia, whose only direct flight goes the other way."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "IRP", "BUX"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
