"""Use case 008 of vc-graph-builder: ['Meesho', 'Groww', 'Bird', 'Ginkgo Bioworks', 'Sendwave']."""

from kgraph import check as check_answer
from kgraph import solve

EXPECTED = solve(['Meesho', 'Groww', 'Bird', 'Ginkgo Bioworks', 'Sendwave'])


def check(run):
    return check_answer(run, EXPECTED)
