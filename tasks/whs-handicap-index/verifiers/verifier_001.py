"""Use case 001 of whs-handicap-index: two years of full rounds at two courses: only the latest 20 count, with blow-up holes capped."""

from handicap import check_answer, expected

EXPECTED = expected("001")


def check(run):
    return check_answer(run, EXPECTED)
