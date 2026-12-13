"""Use case 009 of complementary-or-contrastive: d and l, from the words pasted into the message: d word-initially."""

import phonology

WORDS = phonology.from_prompt("009")
EXPECTED, PAIRS = phonology.solve(*WORDS, "d", "l")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
