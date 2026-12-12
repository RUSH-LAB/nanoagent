"""Use case 002 of complementary-or-contrastive: Spanish d and ð, from the problem set LING 210 PS4 problem 3.txt.

Data: Latin American Spanish; [d] after a pause, [n] and [l], [ð] elsewhere, as in Hualde, J. I. (2005), The
Sounds of Spanish, Cambridge University Press."""

import phonology

WORDS = phonology.from_problem_set(phonology.CASES / "files/002/LING 210 PS4 problem 3.txt")
EXPECTED, PAIRS, RULES = phonology.solve(*WORDS, "d", "ð")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS, RULES)
