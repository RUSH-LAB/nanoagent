"""Use case 007 of flight-router: BER to Reykjavik: BER opened after the snapshot, so airports.dat has no BER."""

from route import answer, check_answer

# The trip as the prompt names it.
ORIGIN, DESTINATION = "BER", "Reykjavik"
EXPECTED = answer(ORIGIN, DESTINATION)


def check(run):
    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)
