"""Use case 003 of pc-recheck-planner: the stages to rerun after dashboard.theme, dedupe.threshold changed."""

from rerun import answer, check_answer, plan_input

# The params the prompt says changed.
CHANGED = ['dashboard.theme', 'dedupe.threshold']
EXPECTED = answer("003", CHANGED)


def check(run):
    return check_answer(run, EXPECTED, plan_input("003", CHANGED))
