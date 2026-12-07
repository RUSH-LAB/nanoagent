"""Use case 001 of flight-router: Tromsø to Ushuaia, written without the ø."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Tromso", "Ushuaia"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
