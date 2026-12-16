"""Use case 009 of event-order-planner: moving_to_lisbon.md, a checklist in sections whose prerequisites cross them."""

from ordering import answer, check_answer, from_checklist

TASKS = from_checklist("009", "moving_to_lisbon.md")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
