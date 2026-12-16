from timeline import check as check_answer
from timeline import solve_exports

EXPECTED = solve_exports(
    "009",
    ["venue-plan.csv","print-supplier.csv","registration-plan.csv"],
    ["Proof Approval","Badge Pickup","Doors Open"],
    {"Sponsor Artwork":6},
)


def check(run):
    return check_answer(run, EXPECTED, named_steps=True)
