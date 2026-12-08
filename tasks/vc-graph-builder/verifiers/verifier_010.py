"""Use case 010 of vc-graph-builder: ['Oklo', 'Rigetti Computing', 'Momentus', 'Embark Trucks', 'Cruise']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Oklo', 'Rigetti Computing', 'Momentus', 'Embark Trucks', 'Cruise'])


def check(run):
    return check_answer(run, EXPECTED)
