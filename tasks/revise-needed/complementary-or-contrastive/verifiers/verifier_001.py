"""Use case 001 of complementary-or-contrastive: Korean l and ɾ, from the words pasted into the message.

Data: Korean in standard Seoul pronunciation; the liquid [l] ~ [ɾ] alternation as in Sohn, H.-M. (1999), The
Korean Language, Cambridge University Press, and the Korean liquids exercise of Fromkin, Rodman & Hyams,
An Introduction to Language (Cengage)."""

import phonology

WORDS = phonology.from_prompt("001")
EXPECTED, PAIRS, RULES = phonology.solve(*WORDS, "l", "ɾ")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS, RULES)
