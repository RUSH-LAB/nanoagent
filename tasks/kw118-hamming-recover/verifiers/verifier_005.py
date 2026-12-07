"""Use case 005 of kw118-hamming-recover: flips at [6, 3, 0, 4, 5, 1, 7, 2, 0, 3]."""

from hamming import answer, check_answer

WORDS = ['1010111', '0111010', '0010110', '1101110', '1110100', '1000000', '1111110', '0001010', '0010110', '0010000']
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
