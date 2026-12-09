"""Use case 008 of tool-index: an analytics server whose descriptions test the sentence rule (U.S., e.g. USD, ? and !, a parenthesis) and the 100-character cut."""

from index import check_answer, expected

EXPECTED = expected("008")


def check(run):
    return check_answer(run, EXPECTED)
