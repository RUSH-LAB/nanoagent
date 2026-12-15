from hamming import FILES, answer, check_answer

frames = (FILES / "008/overnight.log").read_text(encoding="utf-8").splitlines()
WORDS = [line.split()[1] for line in frames]
EXPECTED = answer(WORDS)


def check(run):
    return check_answer(run, WORDS)
