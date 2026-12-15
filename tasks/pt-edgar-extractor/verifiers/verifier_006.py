from filings import answer, check_answer

EXPECTED = answer("harbor_q3.txt")


def check(run):
    return check_answer(run, EXPECTED)
