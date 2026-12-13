"""Use case 009 of whs-handicap-index: only three rounds, the fewest for an index, with a disaster hole."""

from handicap import check_answer, expected

EXPECTED = expected("009")


def check(run):
    return check_answer(run, EXPECTED)
