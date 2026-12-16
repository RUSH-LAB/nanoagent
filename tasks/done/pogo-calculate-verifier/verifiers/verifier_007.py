"""Use case 007 of pogo-calculate-verifier: GIBLE from a egg encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('GIBLE', 'egg', 609, 41, 96)


def check(run):
    return check_answer(run, EXPECTED)
