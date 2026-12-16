from constraints import answer, check_answer, proposal

EXPECTED = answer(0.20, 0.40, 0.20, ["AAPL", "MSFT", "JNJ", "PFE"], *proposal("006"))


def check(run):
    return check_answer(run, EXPECTED)
