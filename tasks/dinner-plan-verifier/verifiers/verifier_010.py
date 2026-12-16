"""Use case 010 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("panna cotta", [step("heat cream", 10, True, burner=True),
                         step("set in fridge", 240, False, after=["heat cream"]),
                         step("unmold and plate", 10, True, after=["set in fridge"])], hold=(0, 15)),
    dish("steak", [step("sear steak", 8, True, burner=True)], hold=(5, 10)),
    dish("asparagus", [step("saute asparagus", 6, True, burner=True)], hold=(0, 5)),
    dish("potatoes", [step("scrub potatoes", 5, True),
                      step("bake potatoes", 60, False, oven=400, after=["scrub potatoes"])], hold=(0, 15)),
], serve="20:00", earliest="13:00", ovens=1, burners=2, changes={(COLD, 400): 15})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
