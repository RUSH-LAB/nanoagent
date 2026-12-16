"""Use case 005 of meal-suggestion: lunch, the goals told in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "lunch",
    "diet": ["vegetarian", "gluten-free", "sesame-free"],
    "max_dishes": 4,
    "max_servings_per_dish": 3,
    "nutrients": {"protein_g": {"min": 65}, "fiber_g": {"min": 35}, "sodium_mg": {"max": 1100}},
}
PLANS = optimal_plans(Kitchen(CASES / "files/005"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
