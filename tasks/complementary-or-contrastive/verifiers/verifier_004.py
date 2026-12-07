"""Use case 004 of complementary-or-contrastive: e and i, from the words pasted into the message."""

import phonology

WORDS = phonology.from_prompt("004")
EXPECTED, PAIRS = phonology.solve(*WORDS, "e", "i")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
