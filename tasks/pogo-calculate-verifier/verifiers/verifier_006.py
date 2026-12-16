"""Use case 006 of pogo-calculate-verifier: MEWTWO from a weather-raid encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('MEWTWO', 'weather-raid', 2929, None, 152)


def check(run):
    return check_answer(run, EXPECTED)
