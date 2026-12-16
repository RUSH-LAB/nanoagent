"""Use case 010 of vc-report-generator: Heap as of 2015."""

from memo import check as check_answer
from memo import solve

EXPECTED = solve("Heap", 2015)


def check(run):
    return check_answer(run, EXPECTED)
