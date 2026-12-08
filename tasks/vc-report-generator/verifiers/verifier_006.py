"""Use case 006 of vc-report-generator: Algolia as of 2017."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Algolia", 2017)


def check(run):
    return check_answer(run, EXPECTED)
