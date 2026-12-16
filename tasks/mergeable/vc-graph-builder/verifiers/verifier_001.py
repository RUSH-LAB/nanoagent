"""Use case 001 of vc-graph-builder: ['DoorDash', 'Instacart', 'Benchling', 'Amplitude', 'Segment']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['DoorDash', 'Instacart', 'Benchling', 'Amplitude', 'Segment'])


def check(run):
    return check_answer(run, EXPECTED)
