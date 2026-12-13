"""Use case 008 of gapmap-venn-regions: most papers carry none of the three tags, three regions empty."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('federated learning', 'differential privacy', 'healthcare')
EXPECTED = solve("008", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
