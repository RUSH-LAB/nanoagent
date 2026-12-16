from timeline import check as check_answer
from timeline import solve_exports

EXPECTED = solve_exports(
    "010",
    ["keeper-plan.csv","grounds-plan.csv","vet-plan.csv"],
    ["Safe Release","Path Open","Visitor Reopening"],
    {"Vet Sample Run":5},
)


def check(run):
    return check_answer(run, EXPECTED, named_steps=True)
