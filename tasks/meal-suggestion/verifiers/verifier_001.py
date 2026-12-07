"""Use case 001 of meal-suggestion: dinner, the diet and nutrient limits in the dietitian's note, the caps in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans, targets

FOLDER = CASES / "files/001"
# The meal and the caps on dishes and servings as the prompt tells them; the diet and limits from the note.
GOALS = {"meal": "dinner", "max_dishes": 3, "max_servings_per_dish": 3, **targets(FOLDER / "dietitian.txt")}
PLANS = optimal_plans(Kitchen(FOLDER), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
