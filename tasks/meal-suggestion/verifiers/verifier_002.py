"""Use case 002 of meal-suggestion: lunch, the goals told in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "lunch",
    "diet": ["dairy-free", "nut-free"],
    "max_dishes": 3,
    "max_servings_per_dish": 2,
    "nutrients": {"protein_g": {"min": 45}, "kcal": {"max": 1100}, "fiber_g": {"min": 25}, "fat_g": {"max": 45}, "sodium_mg": {"max": 800}},
}
PLANS = optimal_plans(Kitchen(CASES / "files/002"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
