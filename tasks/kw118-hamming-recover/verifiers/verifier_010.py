from hamming import answer, check_answer

WORDS = ["0010000", "1111001", "0111010", "1010011", "1011100", "0110101", "1110110", "0011111", "1110000", "0011001", "1011010", "0110011"]
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
