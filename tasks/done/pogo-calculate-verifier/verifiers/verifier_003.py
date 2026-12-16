"""Use case 003 of pogo-calculate-verifier: RAICHU_ALOLA from a weather-wild encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('RAICHU_ALOLA', 'weather-wild', 1839, 33, 118)


def check(run):
    return check_answer(run, EXPECTED)
