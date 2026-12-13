"""Use case 002 of gapmap-venn-regions: the student's dataset standard."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('large language model', 'question answering', 'retrieval augmented generation')
EXPECTED = solve("002", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
