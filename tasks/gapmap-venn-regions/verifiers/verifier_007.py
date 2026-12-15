"""Use case 007 of gapmap-venn-regions: circles named speech, vision, nlp, not in alphabetical order."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('speech', 'vision', 'nlp')
EXPECTED = solve("007", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
