"""Use case 006 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("first pizza", [step("top first pizza", 8, True),
                         step("bake first pizza", 10, False, oven=500, after=["top first pizza"])], hold=(0, 15)),
    dish("second pizza", [step("top second pizza", 8, True),
                          step("bake second pizza", 10, False, oven=500, after=["top second pizza"])], hold=(0, 5)),
    dish("salad", [step("toss salad", 12, True)], hold=(0, 30)),
], serve="18:30", earliest="16:00", ovens=1, burners=0, changes={(COLD, 500): 45})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
