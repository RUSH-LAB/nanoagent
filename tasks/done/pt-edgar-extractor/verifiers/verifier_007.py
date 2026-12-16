from filings import answer, check_answer

EXPECTED = answer("pine_vale_annual.txt")


def check(run):
    return check_answer(run, EXPECTED)
