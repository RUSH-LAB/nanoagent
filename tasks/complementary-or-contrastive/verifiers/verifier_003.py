"""Use case 003 of complementary-or-contrastive: s and ʃ, from the problem set phonology_hw6.txt."""

import phonology

PROBLEM = phonology.from_problem_set(phonology.CASES / "files/003/phonology_hw6.txt")
EXPECTED, PAIRS = phonology.solve(*PROBLEM)


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
