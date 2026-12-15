from metrics import check as check_answer
from metrics import read_csv, solve

EXPECTED, VALUES = solve(read_csv("009", "balances.csv", "Value"), 0.0425, 12)


def check(run):
    return check_answer(run, EXPECTED, VALUES)
