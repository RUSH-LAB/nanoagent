"""Use case 005 of vc-graph-builder: ['GitLab', 'PagerDuty', 'Algolia', 'Bird', 'Cruise', 'Embark Trucks', 'Coinbase', 'Brex']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['GitLab', 'PagerDuty', 'Algolia', 'Bird', 'Cruise', 'Embark Trucks', 'Coinbase', 'Brex'])


def check(run):
    return check_answer(run, EXPECTED)
