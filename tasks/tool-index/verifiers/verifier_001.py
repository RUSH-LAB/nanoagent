"""Use case 001 of tool-index: the compact index of the attached tool list."""

from index import check_answer, expected

EXPECTED = expected("001")


def check(run):
    return check_answer(run, EXPECTED)
