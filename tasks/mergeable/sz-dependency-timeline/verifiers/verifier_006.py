from timeline import check as check_answer
from timeline import solve_exports

EXPECTED = solve_exports(
    "006",
    ["site-programme.csv","controls-programme.csv"],
    ["Controls Checkout","Fire Signoff","Clinic Handover"],
    {"Controls Checkout":8},
)


def check(run):
    return check_answer(run, EXPECTED, named_steps=True)
