"""Use case 005 of complementary-or-contrastive: Japanese s and ʃ, from the problem set ps5.txt, Problem 2.

Data: Tokyo Japanese; [ʃ] before [i], [s] elsewhere in native words, as in Vance, T. J. (2008), The Sounds of
Japanese, Cambridge University Press."""

import phonology

WORDS = phonology.from_problem_set(phonology.CASES / "files/005/ps5.txt", "Problem 2: Japanese")
EXPECTED, PAIRS, RULES = phonology.solve(*WORDS, "s", "ʃ")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS, RULES)
