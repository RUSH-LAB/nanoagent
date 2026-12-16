from filings import answer, check_answer

EXPECTED = answer("mayridge.txt")


def check(run):
    return check_answer(run, EXPECTED)
