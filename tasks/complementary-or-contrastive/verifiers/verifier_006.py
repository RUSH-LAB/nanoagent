"""Use case 006 of complementary-or-contrastive: k and q, from the words pasted into the message: q after some vowels."""

import phonology

WORDS = phonology.from_prompt("006")
EXPECTED, PAIRS = phonology.solve(*WORDS, "k", "q")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
