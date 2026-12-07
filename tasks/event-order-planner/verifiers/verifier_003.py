"""Use case 003 of event-order-planner: office_move_plan.csv."""

from ordering import answer, check_answer, from_csv

TASKS = from_csv("003", "office_move_plan.csv")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
