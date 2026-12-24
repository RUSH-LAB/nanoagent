"""Use case 003 of kw118-hamming-recover: flips at [7, 7, 1, 3, 0, 6, 2, 5]."""

from hamming import answer, check_answer

WORDS = ['1011011', '1001101', '1000000', '1110110', '1001100', '0111110', '0111001', '0101110']
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
