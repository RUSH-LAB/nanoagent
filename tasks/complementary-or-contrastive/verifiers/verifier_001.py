"""Use case 001 of complementary-or-contrastive: ʃ and s, from the words pasted into the message."""

import phonology

WORDS = phonology.from_prompt("001")
EXPECTED, PAIRS = phonology.solve(*WORDS, "ʃ", "s")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS)
