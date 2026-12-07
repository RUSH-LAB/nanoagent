"""Use case 003 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("salmon", [step("marinate salmon", 10, True),
                    step("bake salmon", 15, False, oven=400, after=["marinate salmon"])], hold=(0, 5)),
    dish("rolls", [step("shape rolls", 15, True),
                   step("bake rolls", 20, False, oven=450, after=["shape rolls"])], hold=(0, 20)),
    dish("rice", [step("rinse rice", 5, True),
                  step("simmer rice", 20, False, burner=True, after=["rinse rice"])], hold=(0, 10)),
    dish("asparagus", [step("blanch asparagus", 6, True, burner=True)], hold=(0, 5)),
], serve="19:00", earliest="17:00", ovens=2, burners=2, changes={(COLD, 400): 15, (COLD, 450): 20, (400, 450): 7})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
