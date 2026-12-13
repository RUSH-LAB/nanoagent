"""Use case 007 of complementary-or-contrastive: t and ʔ, from a worksheet: ʔ word-finally."""

import phonology

PROBLEM = phonology.from_problem_set(phonology.CASES / "files/007/LIN2010_worksheet7.txt")
EXPECTED, PAIRS = phonology.solve(*PROBLEM)


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
