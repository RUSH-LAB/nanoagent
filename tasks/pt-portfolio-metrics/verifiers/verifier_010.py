from metrics import check as check_answer
from metrics import read_csv, solve

EXPECTED, VALUES = solve(read_csv("010", "balances.csv", "Value"), 0.02, 52)


def check(run):
    return check_answer(run, EXPECTED, VALUES)
