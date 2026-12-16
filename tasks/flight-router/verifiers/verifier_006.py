"""Use case 006 of flight-router: Boston to Zermatt, which has no airport in the files."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "Boston", "Zermatt"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
