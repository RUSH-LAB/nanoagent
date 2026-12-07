"""Use case 002 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("lasagna", [step("assemble lasagna", 25, True),
                     step("bake lasagna", 45, False, oven=375, after=["assemble lasagna"])], hold=(10, 20)),
    dish("salad", [step("make salad", 10, True)], hold=(0, 30)),
], serve="18:30", earliest="17:15", ovens=1, burners=2, changes={(COLD, 375): 13})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
