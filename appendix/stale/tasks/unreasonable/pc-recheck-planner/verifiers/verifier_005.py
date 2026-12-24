"""Use case 005 of pc-recheck-planner: the stages to rerun after risk.window, bt.costs changed."""

from rerun import answer, check_answer, plan_input

# The params the prompt says changed.
CHANGED = ['risk.window', 'bt.costs']
EXPECTED = answer("005", CHANGED)


def check(run):
    return check_answer(run, EXPECTED, plan_input("005", CHANGED))
