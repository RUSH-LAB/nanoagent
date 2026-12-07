"""Use case 004 of pc-claim-allocation: the coinsurance lands on an exact half cent, which rounds up."""

from claims import answer, check_answer, lines_of

# Each claim's terms as the prompt states them, in cents and basis points; its lines from the case's eob.csv.
EXPECTED = answer([
    ("PT-20931", "health", lines_of("004", "eob.csv"), 25000, 0, 1500, 300000),
])


def check(run):
    return check_answer(run, EXPECTED)
