"""Use case 001 of pc-recheck-planner: the stages to rerun after featurize.ngrams changed."""

from rerun import answer, check_answer, plan_input

# The params the prompt says changed.
CHANGED = ['featurize.ngrams']
EXPECTED = answer("001", CHANGED)


def check(run):
    return check_answer(run, EXPECTED, plan_input("001", CHANGED))
