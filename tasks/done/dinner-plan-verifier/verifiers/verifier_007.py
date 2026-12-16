"""Use case 007 of dinner-plan-verifier: the latest start for the dinner the prompt describes."""

from dinner import COLD, answer, check_answer, dinner, dish, step

# The dinner as the prompt tells it: each step's minutes, whether it needs the cook, its oven temperature or burner,
# what it follows, each dish's window before serving, the kitchen and the oven's heating times.
DINNER = dinner([
    dish("bread", [step("knead dough", 10, True),
                   step("first rise", 60, False, after=["knead dough"]),
                   step("shape loaf", 5, True, after=["first rise"]),
                   step("second rise", 45, False, after=["shape loaf"]),
                   step("bake bread", 30, False, oven=450, after=["second rise"])], hold=(20, 60)),
    dish("chili", [step("brown meat and onions", 25, True, burner=True),
                   step("simmer chili", 150, False, burner=True, after=["brown meat and onions"])]),
], serve="19:30", earliest="12:00", ovens=1, burners=4, changes={(COLD, 450): 25})
EXPECTED = answer(DINNER)


def check(run):
    return check_answer(run, EXPECTED)
