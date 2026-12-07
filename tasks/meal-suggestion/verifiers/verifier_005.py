"""Use case 005 of meal-suggestion: lunch for the sender's partner, the diet and nutrient limits in the nutritionist's
note, the caps in the forwarded message."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans, targets

FOLDER = CASES / "files/005"
# The meal and the caps on dishes and servings as the message tells them; the diet and limits from the note.
GOALS = {"meal": "lunch", "max_dishes": 4, "max_servings_per_dish": 3, **targets(FOLDER / "nutritionist.txt")}
PLANS = optimal_plans(Kitchen(FOLDER), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
