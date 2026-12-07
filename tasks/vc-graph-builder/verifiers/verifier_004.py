"""Use case 004 of vc-graph-builder: ['Heap', 'Segment', 'Amplitude']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Heap', 'Segment', 'Amplitude'])


def check(run):
    return check_answer(run, EXPECTED)
