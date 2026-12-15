"""Use case 002 of pumping-quiz: four non-regularity problems over a and b covering blocks, counts, palindromes and squares."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("a", "b"), [10] * 4, [NONREGULAR] * 4, families=("blocks", "counts", "palindromes", "squares"))
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "002")
