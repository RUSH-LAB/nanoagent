"""Use case 008 of pogo-calculate-verifier: RAICHU from a wild encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('RAICHU', 'wild', 951, None, 88, 0)


def check(run):
    return check_answer(run, EXPECTED)
