from timeline import check as check_answer
from timeline import solve_exports

EXPECTED = solve_exports(
    "007",
    ["gallery-build.csv","collections-register.csv"],
    ["Lighting Focus","Collection Signoff","Public Opening"],
    {"Crate Arrival":14},
)


def check(run):
    return check_answer(run, EXPECTED, named_steps=True)
