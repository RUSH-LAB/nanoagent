"""Use case 009 of vc-graph-builder: ['Segment', 'Lever', 'Heap', 'Checkr', 'Deel', 'Amplitude', 'Weave']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Segment', 'Lever', 'Heap', 'Checkr', 'Deel', 'Amplitude', 'Weave'])


def check(run):
    return check_answer(run, EXPECTED)
