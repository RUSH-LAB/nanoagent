"""Use case 002 of vc-graph-builder: ['Airbnb']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Airbnb'])


def check(run):
    return check_answer(run, EXPECTED)
