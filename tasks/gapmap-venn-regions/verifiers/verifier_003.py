"""Use case 003 of gapmap-venn-regions: the student's dataset standard."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('instruction tuning', 'reinforcement learning', 'large language model')
EXPECTED = solve("003", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
