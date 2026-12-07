"""Use case 002 of event-order-planner: the tasks told in the prompt."""

from ordering import answer, check_answer

# The tasks and what each comes after, as the prompt tells them.
TASKS = {
    "Set the date": [],
    "Book the venue": ["Set the date"],
    "Finalise the guest list": ["Book the venue"],
    "Send the invitations": ["Finalise the guest list", "Book the venue"],
    "Order the cake": ["Cake tasting"],
}
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
