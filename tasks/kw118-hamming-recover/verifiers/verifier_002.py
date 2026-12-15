"""One received word per line of the radio log."""

from hamming import FILES, answer, check_answer

WORDS = (FILES / "002/rx_log.txt").read_text(encoding="utf-8").splitlines()
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
