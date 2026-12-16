"""Use case 004 of complementary-or-contrastive: German ç and x, from the words pasted into the message.

Data: Standard German; the ich-Laut [ç] and ach-Laut [x], [x] after back vowels, as in Wiese, R. (1996), The
Phonology of German, Oxford University Press, and Kohler, K. (1999), "German", Handbook of the
International Phonetic Association."""

import phonology

WORDS = phonology.from_prompt("004")
EXPECTED, PAIRS, RULES = phonology.solve(*WORDS, "ç", "x")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS, RULES)
