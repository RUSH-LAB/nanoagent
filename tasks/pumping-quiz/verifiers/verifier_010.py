"""Use case 010 of pumping-quiz: three non-regularity problems over 0 and 1 including palindromes and copies."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("0", "1"), [10] * 3, [NONREGULAR] * 3, families=("palindromes", "copies"))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "010")
