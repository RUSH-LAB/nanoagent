"""Use case 010 of flight-router: Whistler to Seattle: Whistler's airport has no flight out."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Whistler", "Seattle"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
