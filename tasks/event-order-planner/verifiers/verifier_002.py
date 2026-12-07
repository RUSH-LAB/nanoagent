"""Use case 002 of event-order-planner: the tasks told in the prompt."""

from ordering import answer, check_answer

# The tasks and what each comes after, as the prompt tells them.
TASKS = {
    "setting the date": [],
    "booking the venue": ["setting the date"],
    "finalising the guest list": ["booking the venue"],
    "sending the invitations": ["finalising the guest list", "booking the venue"],
    "ordering the cake": ["setting the date"],
}
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
