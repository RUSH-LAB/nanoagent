"""Use case 003 of meal-suggestion: breakfast, the goals told in the prompt."""

from meals import CASES, answer, check_plan, dishes, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "breakfast",
    "diet": ["vegan"],
    "max_dishes": 2,
    "max_servings_per_dish": 2,
    "nutrients": {"protein_g": {"min": 40}, "kcal": {"max": 1100}, "fiber_g": {"min": 20}},
}
PLANS = optimal_plans(dishes(CASES / "files/003"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
