"""Use case 005 of vc-report-generator: Bird as of 2017."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Bird", 2017)


def check(run):
    return check_answer(run, EXPECTED)
