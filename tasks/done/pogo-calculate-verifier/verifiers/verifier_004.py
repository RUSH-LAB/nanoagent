"""Use case 004 of pogo-calculate-verifier: LARVITAR from a egg encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('LARVITAR', 'egg', 509, 18, 84)


def check(run):
    return check_answer(run, EXPECTED)
