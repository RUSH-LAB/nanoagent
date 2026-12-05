"""Use case 002 of meal-suggestion: lunch, the goals in goals.json."""

import json

from meals import CASES, Kitchen, answer, check_plan, optimal_plans

FOLDER = CASES / "files/002"
PLANS = optimal_plans(Kitchen(FOLDER), json.loads((FOLDER / "goals.json").read_text(encoding="utf-8")))
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
