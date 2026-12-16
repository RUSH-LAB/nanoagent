"""Use case 005 of pogo-calculate-verifier: GIBLE from a research encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('GIBLE', 'research', 453, None, 83, 3)


def check(run):
    return check_answer(run, EXPECTED)
