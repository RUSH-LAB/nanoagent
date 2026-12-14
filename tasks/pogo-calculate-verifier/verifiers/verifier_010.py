"""Use case 010 of pogo-calculate-verifier: DRAGONITE from a research encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('DRAGONITE', 'research', 1619, None, 115, 4)


def check(run):
    return check_answer(run, EXPECTED)
