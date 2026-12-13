"""Use case 005 of whs-handicap-index: a very high handicapper: course handicaps over 18 give two strokes on the hardest holes."""

from handicap import check_answer, expected

EXPECTED = expected("005")


def check(run):
    return check_answer(run, EXPECTED)
