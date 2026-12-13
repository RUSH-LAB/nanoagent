"""Use case 002 of complementary-or-contrastive: r and d, from the problem set LING 210 PS4 problem 3.txt."""

import phonology

PROBLEM = phonology.from_problem_set(phonology.CASES / "files/002/LING 210 PS4 problem 3.txt")
EXPECTED, PAIRS = phonology.solve(*PROBLEM)


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
