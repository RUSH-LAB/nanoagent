from filings import answer, check_answer

EXPECTED = answer("alder_half_year.txt")


def check(run):
    return check_answer(run, EXPECTED)
