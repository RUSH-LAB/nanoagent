"""Use case 002 of meal-suggestion: lunch, the diet and nutrient limits in targets.txt, the caps in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans, targets

FOLDER = CASES / "files/002"
# The meal and the caps on dishes and servings as the prompt tells them; the diet and limits from the note.
GOALS = {"meal": "lunch", "max_dishes": 3, "max_servings_per_dish": 2, **targets(FOLDER / "targets.txt")}
PLANS = optimal_plans(Kitchen(FOLDER), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
