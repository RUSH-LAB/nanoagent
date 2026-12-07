"""Use case 001 of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = ['Kodiak', 'Dutch Harbor', 'Akutan', 'Adak']
PLUGS = [(1, 1), (3, 1), (4, 3)]
STACK_LIMIT = 58
BALANCE_LIMIT = 54
EXPECTED = answer("001", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
