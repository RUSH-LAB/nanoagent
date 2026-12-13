"""Use case 008 of whs-handicap-index: two exceptional scores a month apart whose reductions add up."""

from handicap import check_answer, expected

EXPECTED = expected("008")


def check(run):
    return check_answer(run, EXPECTED)
