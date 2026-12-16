"""Use case 003 of pc-claim-allocation: a batch: deductible used past its amount, an auto claim, a binding cap."""

from claims import answer, check_answer, lines_of

# Each claim's terms as the claims.csv states them, in cents and basis points; its lines from the case's lines.csv.
EXPECTED = answer([
    ("H-2291", "health", lines_of("003", "lines.csv", "H-2291"), 200000, 240000, 1000, 1000000),
    ("A-0874", "auto", lines_of("003", "lines.csv", "A-0874"), 100000, 0, 0, 800000),
    ("H-2302", "health", lines_of("003", "lines.csv", "H-2302"), 50000, 0, 3000, 40000),
])


def check(run):
    return check_answer(run, EXPECTED)
