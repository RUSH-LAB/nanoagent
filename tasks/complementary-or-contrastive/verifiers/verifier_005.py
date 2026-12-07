"""Use case 005 of complementary-or-contrastive: s and h, from the problem set ps5.txt, Problem 2: Marequi."""

import phonology

WORDS = phonology.from_problem_set(phonology.CASES / "files/005/ps5.txt", "Problem 2: Marequi")
EXPECTED, PAIRS = phonology.solve(*WORDS, "s", "h")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
