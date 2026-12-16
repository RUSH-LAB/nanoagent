"""Use case 010 of event-order-planner: design_board.csv and engineering_board.csv, two exports whose tasks depend
on each other's; the list is every row of both."""

from ordering import answer, check_answer, from_csv

TASKS = from_csv("010", "design_board.csv") | from_csv("010", "engineering_board.csv")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
