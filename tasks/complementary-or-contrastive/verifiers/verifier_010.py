"""Use case 010 of complementary-or-contrastive: k and q, from the last of three problems in a problem set: contrastive."""

import phonology

WORDS = phonology.from_problem_set(phonology.CASES / "files/010/PS6.txt", "Problem 3: Kwapeli")
EXPECTED, PAIRS = phonology.solve(*WORDS, "k", "q")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
