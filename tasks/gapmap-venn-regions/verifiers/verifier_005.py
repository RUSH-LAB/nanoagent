"""Use case 005 of gapmap-venn-regions: the student's dataset edge-cases."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('llm', 'transformer', 'quantum computing')
EXPECTED = solve("005", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
