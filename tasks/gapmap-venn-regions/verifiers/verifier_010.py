"""Use case 010 of gapmap-venn-regions: untidy tags: a repeated tag, an empty Tags cell, spaces around semicolons."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('imitation learning', 'reinforcement learning', 'robotics')
EXPECTED = solve("010", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
