"""Use case 007 of vc-graph-builder: the two partners' lists merged, the first one's first, each company once."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(list(dict.fromkeys(['Brex', 'Coinbase', 'Truebill'] + ['Coinbase', 'Groww', 'Sendwave'])))


def check(run):
    return check_answer(run, EXPECTED)
