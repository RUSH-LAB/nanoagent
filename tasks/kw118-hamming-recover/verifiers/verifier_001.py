"""Use case 001 of kw118-hamming-recover: flips at [3, 0, 6, 1]."""

from hamming import answer, check_answer

WORDS = ['0110101', '0011001', '1000001', '1110011']
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
