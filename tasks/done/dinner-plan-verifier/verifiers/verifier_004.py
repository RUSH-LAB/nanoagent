"""Use case 004 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("rice", [step("simmer rice", 40, False, burner=True)], hold=(0, 10)),
    dish("tofu", [step("cut tofu", 5, True),
                  step("braise tofu", 40, False, burner=True, after=["cut tofu"])], hold=(0, 10)),
    dish("greens", [step("wash greens", 5, True),
                    step("stir-fry greens", 10, True, burner=True, after=["wash greens"])], hold=(0, 5)),
], serve="19:30", earliest="17:00", ovens=0, burners=2)
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
