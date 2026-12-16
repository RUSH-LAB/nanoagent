"""Use case 005 of event-order-planner: the tasks told in the prompt."""

from ordering import answer, check_answer

# The tasks and what each comes after, as the prompt tells them.
TASKS = {
    "plumbing": [],
    "electrics": [],
    "plastering": ["electrics"],
    "painting": ["plastering"],
    "flooring": ["painting"],
    "kitchen fitting": ["electrics", "plumbing"],
}
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
