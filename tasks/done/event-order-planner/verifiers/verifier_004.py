"""Use case 004 of event-order-planner: launch_checklist.md."""

from ordering import answer, check_answer, from_checklist

TASKS = from_checklist("004", "launch_checklist.md")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
