"""Use case 001 of meal-suggestion: dinner, the goals in goals.json."""

import json

from meals import CASES, answer, check_plan, dishes, optimal_plans

FOLDER = CASES / "files/001"
PLANS = optimal_plans(dishes(FOLDER), json.loads((FOLDER / "goals.json").read_text(encoding="utf-8")))
EXPECTED = answer(PLANS)


def check(run):
    return check_plan(run, PLANS)
