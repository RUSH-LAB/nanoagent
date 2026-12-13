"""Use case 008 of complementary-or-contrastive: o and u, from a practice quiz: the environment turns on syllables."""

import phonology

PROBLEM = phonology.from_problem_set(phonology.CASES / "files/008/quiz3.txt")
EXPECTED, PAIRS = phonology.solve(*PROBLEM)


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
