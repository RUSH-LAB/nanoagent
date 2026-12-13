"""Use case 004 of whs-handicap-index: sixteen rounds, then an exceptional score that lowers every recent differential."""

from handicap import check_answer, expected

EXPECTED = expected("004")


def check(run):
    return check_answer(run, EXPECTED)
