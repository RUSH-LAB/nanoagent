from constraints import answer, check_answer, proposal

EXPECTED = answer(0.20, 0.35, 0.05, ["NVDA", "AMD", "PFE", "CVS", "GE"], *proposal("010"))


def check(run):
    return check_answer(run, EXPECTED)
