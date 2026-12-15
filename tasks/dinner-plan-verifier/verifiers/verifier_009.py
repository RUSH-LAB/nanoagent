"""Use case 009 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("potatoes", [step("peel and cut potatoes", 15, True),
                      step("roast potatoes", 45, False, oven=450, after=["peel and cut potatoes"])], hold=(0, 30)),
    dish("cod", [step("season cod", 5, True),
                 step("bake cod", 12, False, oven=350, after=["season cod"])], hold=(0, 5)),
    dish("green beans", [step("saute green beans", 8, True, burner=True)], hold=(0, 5)),
], serve="19:00", earliest="15:00", ovens=1, burners=2, changes={(COLD, 450): 22, (COLD, 350): 15, (350, 450): 20})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
