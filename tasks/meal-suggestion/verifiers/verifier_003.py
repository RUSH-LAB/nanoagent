"""Use case 003 of meal-suggestion: breakfast, the goals told in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "breakfast",
    "diet": ["vegan"],
    "max_dishes": 2,
    "max_servings_per_dish": 2,
    "nutrients": {"protein_g": {"min": 35}, "kcal": {"max": 1200}, "fiber_g": {"min": 20}},
}
PLANS = optimal_plans(Kitchen(CASES / "files/003"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
