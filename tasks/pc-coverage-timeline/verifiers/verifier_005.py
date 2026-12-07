"""Use case 005 of pc-coverage-timeline: each claim's version and terms on its loss date."""

from timeline import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
