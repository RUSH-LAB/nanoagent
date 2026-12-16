"""Use case 003 of vc-graph-builder: ['Benchling', 'Amplitude', 'Casetext', 'Codecademy', 'Clipboard']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Benchling', 'Amplitude', 'Casetext', 'Codecademy', 'Clipboard'])


def check(run):
    return check_answer(run, EXPECTED)
