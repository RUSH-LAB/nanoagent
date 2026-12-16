"""Use case 001 of pogo-calculate-verifier: MEWTWO from a raid encounter."""

from pogo import check as check_answer
from pogo import solve

# The catch the message describes: species or form, encounter, CP, trainer level, max HP, appraisal stars.
EXPECTED = solve('MEWTWO', 'raid', 2387)


def check(run):
    return check_answer(run, EXPECTED)
