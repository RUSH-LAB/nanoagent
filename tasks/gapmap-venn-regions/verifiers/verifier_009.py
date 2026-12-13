"""Use case 009 of gapmap-venn-regions: a 40-paper seminar sheet with Year, Venue and Notes columns."""

from venn import check as check_answer
from venn import solve

# The three tags the message asks for, in its order.
A, B, C = ('reasoning', 'evaluation', 'alignment')
EXPECTED = solve("009", A, B, C)


def check(run):
    return check_answer(run, EXPECTED)
