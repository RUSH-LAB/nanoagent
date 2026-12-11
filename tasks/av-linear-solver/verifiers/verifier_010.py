"""Use case 010 of av-linear-solver: hourly rates of three kitchen roles from the attached weekly hours and wage bills."""

from linear import answer, check_answer
from sheet import facts

NAMES = ["kitchen porter", "line cook", "sous chef"]
A, B = facts("files/010/wages_summary_Q3.csv", ["Kitchen porter hours", "Line cook hours", "Sous chef hours"], "Wage bill")
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
