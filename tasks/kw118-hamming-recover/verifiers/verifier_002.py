"""Use case 002 of kw118-hamming-recover: flips at [0, 5, 2, 7, 4, 0]."""

from hamming import answer, check_answer

WORDS = ['0011001', '0000100', '0111001', '1011011', '0001000', '1111111']
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
