"""Use case 002 of whs-handicap-index: a beginner's first five rounds: holes capped at par plus five until there is an index, then an exceptional score."""

from handicap import check_answer, expected

EXPECTED = expected("002")


def check(run):
    return check_answer(run, EXPECTED)
