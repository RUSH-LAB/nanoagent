"""Use case 003 of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = ['Apra', 'Saipan', 'Tinian', 'Rota']
PLUGS = [(2, 1), (2, 2), (3, 3)]
STACK_LIMIT = 59
BALANCE_LIMIT = 35
EXPECTED = answer("003", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
