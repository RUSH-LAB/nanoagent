from ratings import check_answer, expected

EXPECTED = expected("006")


def check(run):
    return check_answer(run, EXPECTED)
