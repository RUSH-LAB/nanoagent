from hamming import FILES, answer, check_answer

WORDS = (FILES / "009/counter.txt").read_text(encoding="utf-8").splitlines()
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
