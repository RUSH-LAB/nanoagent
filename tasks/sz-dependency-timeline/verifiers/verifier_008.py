from timeline import check as check_answer
from timeline import solve_exports

EXPECTED = solve_exports(
    "008",
    ["branch-setup.csv","moving-company.csv"],
    ["Public Desk Setup","Library Reopen","Lease Handover"],
)


def check(run):
    return check_answer(run, EXPECTED, named_steps=True)
