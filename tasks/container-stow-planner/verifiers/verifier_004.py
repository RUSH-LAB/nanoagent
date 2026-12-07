"""Use case 004 of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = ['Suva', 'Lautoka', 'Levuka', 'Savusavu']
PLUGS = [(1, 2), (3, 1), (3, 3)]
STACK_LIMIT = 63
BALANCE_LIMIT = 27
EXPECTED = answer("004", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
