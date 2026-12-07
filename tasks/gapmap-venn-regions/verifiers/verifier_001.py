"""Use case 001 of gapmap-venn-regions: the student's dataset small."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('nlp', 'speech', 'deep learning')
EXPECTED = solve("001", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
