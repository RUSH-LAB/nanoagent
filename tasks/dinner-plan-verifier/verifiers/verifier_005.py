"""Use case 005 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("pork", [step("sear pork", 10, True, burner=True),
                  step("roast pork", 35, False, oven=400, after=["sear pork"])], hold=(10, 20)),
    dish("apples", [step("slice apples", 10, True),
                    step("bake apples", 25, False, oven=350, after=["slice apples"])], hold=(0, 60)),
    dish("polenta", [step("stir polenta", 25, True, burner=True)], hold=(0, 5)),
], serve="18:00", earliest="16:30", ovens=1, burners=2, changes={(COLD, 350): 13, (COLD, 400): 15, (350, 400): 7})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
