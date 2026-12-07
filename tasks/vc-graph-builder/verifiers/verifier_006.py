"""Use case 006 of vc-graph-builder: ['The Athletic', 'Twitch', 'Dropbox']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['The Athletic', 'Twitch', 'Dropbox'])


def check(run):
    return check_answer(run, EXPECTED)
