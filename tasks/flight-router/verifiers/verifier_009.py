"""Use case 009 of flight-router: Bora Bora to Svolvær, written without the æ, a long route."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Bora Bora", "Svolvaer"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
