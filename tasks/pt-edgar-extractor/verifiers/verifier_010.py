from filings import answer, check_answer

EXPECTED = answer("north_pier.txt")


def check(run):
    return check_answer(run, EXPECTED)
