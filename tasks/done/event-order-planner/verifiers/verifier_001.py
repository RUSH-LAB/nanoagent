"""Use case 001 of event-order-planner: conference_tasks.csv."""

from ordering import answer, check_answer, from_csv

TASKS = from_csv("001", "conference_tasks.csv")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
