"""Use case 007 of whs-handicap-index: a low handicapper switching between back and middle tees at three courses."""

from handicap import check_answer, expected

EXPECTED = expected("007")


def check(run):
    return check_answer(run, EXPECTED)
