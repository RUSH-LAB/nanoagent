"""Use case 004 of gapmap-venn-regions: the student's dataset edge-cases."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('large language model', 'retrieval', 'reasoning')
EXPECTED = solve("004", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
