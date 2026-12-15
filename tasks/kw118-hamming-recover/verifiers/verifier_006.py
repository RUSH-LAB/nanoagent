from hamming import answer, check_answer

WORDS = ["0000000", "1000000", "0100000", "0010000", "0001000", "0000100", "0000010", "0000001", "0000000"]
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
