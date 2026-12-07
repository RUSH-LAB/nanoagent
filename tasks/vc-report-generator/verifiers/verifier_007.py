"""Use case 007 of vc-report-generator: Lucira Health as of 2015."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Lucira Health", 2015)


def check(run):
    return check_answer(run, EXPECTED)
