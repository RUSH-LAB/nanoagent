"""Use case 008 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("mac and cheese", [step("boil macaroni", 9, False, burner=True),
                            step("whisk cheese sauce", 12, True, burner=True),
                            step("stir and top", 5, True, after=["boil macaroni", "whisk cheese sauce"]),
                            step("bake mac and cheese", 25, False, oven=375, after=["stir and top"])], hold=(5, 15)),
    dish("broccoli", [step("cut broccoli", 8, True),
                      step("steam broccoli", 6, False, burner=True, after=["cut broccoli"])], hold=(0, 5)),
], serve="18:00", earliest="16:15", ovens=1, burners=2, changes={(COLD, 375): 14})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
