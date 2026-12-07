"""Use case 002 of pogo-calculate-verifier: DRAGONITE from a wild encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('DRAGONITE', 'wild', 2530, 27, 145, 2)


def check(run):
    return check_answer(run, EXPECTED)
