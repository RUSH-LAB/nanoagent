"""Use case 003 of whs-handicap-index: nine-hole rounds left out and a round stopped after fifteen holes filled in at net par."""

from handicap import check_answer, expected

EXPECTED = expected("003")


def check(run):
    return check_answer(run, EXPECTED)
