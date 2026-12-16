from replay import check_answer, expected

EXPECTED = expected("010", 3000, {"AAPL": 210, "MSFT": 415})


def check(run):
    return check_answer(run, EXPECTED)
