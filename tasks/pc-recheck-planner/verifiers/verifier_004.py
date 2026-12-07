"""Use case 004 of pc-recheck-planner: the stages to rerun after table.digits changed."""

from rerun import answer, check_answer, plan_input

# The params the prompt says changed.
CHANGED = ['table.digits']
EXPECTED = answer("004", CHANGED)


def check(run):
    return check_answer(run, EXPECTED, plan_input("004", CHANGED))
