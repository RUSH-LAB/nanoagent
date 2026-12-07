"""Use case 005 of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = ['Tromso', 'Hammerfest', 'Honningsvag', 'Vardo']
PLUGS = [(1, 3), (2, 2), (3, 1)]
STACK_LIMIT = 53
BALANCE_LIMIT = 4
EXPECTED = answer("005", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
