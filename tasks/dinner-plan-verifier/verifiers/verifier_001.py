"""Use case 001 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("chicken", [step("prep chicken", 15, True),
                     step("roast chicken", 70, False, oven=425, after=["prep chicken"])], hold=(10, 30)),
    dish("mash", [step("peel potatoes", 15, True),
                  step("boil potatoes", 20, False, burner=True, after=["peel potatoes"]),
                  step("mash potatoes", 5, True, after=["boil potatoes"])], hold=(0, 15)),
    dish("gravy", [step("make gravy", 10, True, burner=True)], hold=(0, 5)),
], serve="18:30", earliest="14:00", ovens=1, burners=2, changes={(COLD, 425): 17})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
