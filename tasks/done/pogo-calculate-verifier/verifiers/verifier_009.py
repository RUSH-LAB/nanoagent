"""Use case 009 of pogo-calculate-verifier: LARVITAR from a wild encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('LARVITAR', 'wild', 757, 44, 108)


def check(run):
    return check_answer(run, EXPECTED)
