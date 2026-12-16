"""Use case 002 of pc-claim-allocation: the auto deductible is per event: the $300 paid on an earlier claim does not reduce it."""

from claims import answer, check_answer, lines_of

# Each claim's terms as the prompt states them, in cents and basis points; its lines from the case's estimate.csv.
EXPECTED = answer([
    ("AU-55102", "auto", lines_of("002", "estimate.csv"), 50000, 30000, 0, 1500000),
])


def check(run):
    return check_answer(run, EXPECTED)
