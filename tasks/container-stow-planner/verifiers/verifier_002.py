"""Use case 002 of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = ['Nassau', 'Freeport', 'Marsh Harbour', 'George Town']
PLUGS = [(1, 3), (2, 2), (3, 3)]
STACK_LIMIT = 59
BALANCE_LIMIT = 60
EXPECTED = answer("002", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
