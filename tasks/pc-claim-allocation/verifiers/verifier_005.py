"""Use case 005 of pc-claim-allocation: the per-admission cap binds."""

from claims import answer, check_answer, lines_of

# Each claim's terms as the prompt states them, in cents and basis points; its lines from the case's itemized_bill.csv.
EXPECTED = answer([
    ("IP-70318", "health", lines_of("005", "itemized_bill.csv"), 100000, 40000, 2000, 1500000),
])


def check(run):
    return check_answer(run, EXPECTED)
