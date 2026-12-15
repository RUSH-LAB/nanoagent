from ratings import check_answer, expected

EXPECTED = expected("004")


def check(run):
    return check_answer(run, EXPECTED)
