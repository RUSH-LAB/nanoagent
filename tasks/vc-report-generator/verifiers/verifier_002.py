"""Use case 002 of vc-report-generator: Instacart as of 2014."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Instacart", 2014)


def check(run):
    return check_answer(run, EXPECTED)
