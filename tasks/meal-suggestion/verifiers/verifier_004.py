"""Use case 004 of meal-suggestion: dinner, the goals told in the prompt."""

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

# The goals as the prompt tells them.
GOALS = {
    "meal": "dinner",
    "diet": ["vegan", "gluten-free"],
    "max_dishes": 3,
    "max_servings_per_dish": 2,
    "nutrients": {"protein_g": {"min": 80}, "kcal": {"max": 1800}},
}
PLANS = optimal_plans(Kitchen(CASES / "files/004"), GOALS)
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
