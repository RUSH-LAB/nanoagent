"""Use case 004 of meal-suggestion: dinner, the goals told in the prompt."""

from meals import CASES, answer, check_plan, dishes, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "dinner",
    "diet": ["vegan", "gluten-free"],
    "max_dishes": 3,
    "max_servings_per_dish": 2,
    "nutrients": {"protein_g": {"min": 85}, "kcal": {"max": 1650}, "fiber_g": {"min": 55}, "sodium_mg": {"max": 1800}},
}
PLANS = optimal_plans(dishes(CASES / "files/004"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
