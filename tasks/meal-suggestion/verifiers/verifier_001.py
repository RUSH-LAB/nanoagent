"""Use case 001 of meal-suggestion: dinner, the goals told in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "dinner",
    "diet": ["vegetarian"],
    "max_dishes": 3,
    "max_servings_per_dish": 3,
    "nutrients": {"protein_g": {"min": 65}, "kcal": {"max": 1600}, "fiber_g": {"min": 20}},
}
PLANS = optimal_plans(Kitchen(CASES / "files/001"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
