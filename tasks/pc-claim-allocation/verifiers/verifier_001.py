"""Use case 001 of pc-claim-allocation: the patient owes nothing of the billed-minus-allowed difference."""

from claims import answer, check_answer, lines_of

# Each claim's terms as the prompt states them, in cents and basis points; its lines from the case's eob.csv.
EXPECTED = answer([
    ("88-4471", "health", lines_of("001", "eob.csv"), 150000, 115000, 2000, 500000),
])


def check(run):
    return check_answer(run, EXPECTED)
