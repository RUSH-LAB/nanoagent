"""Use case 004 of flight-router: Lifou in New Caledonia to Paris, which no route joins."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Lifou", "Paris"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
