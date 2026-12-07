"""Use case 004 of kw118-hamming-recover: flips at [4, 2, 1, 0]."""

from hamming import answer, check_answer

WORDS = ['1100001', '0010011', '0011010', '0010110']
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
