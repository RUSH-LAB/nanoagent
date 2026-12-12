"""Use case 003 of complementary-or-contrastive: Hindi p and pʰ, from the problem set phonology_hw6.txt.

Data: Hindi, whose aspirated and plain stops contrast ([pəl] 'moment', [pʰəl] 'fruit'), as in Ohala, M. (1999),
"Hindi", Handbook of the International Phonetic Association, Cambridge University Press; glosses from
McGregor, R. S. (1993), The Oxford Hindi-English Dictionary."""

import phonology

WORDS = phonology.from_problem_set(phonology.CASES / "files/003/phonology_hw6.txt")
EXPECTED, PAIRS, RULES = phonology.solve(*WORDS, "p", "pʰ")


def check(run):
    return phonology.check(run, EXPECTED, PAIRS, RULES)
