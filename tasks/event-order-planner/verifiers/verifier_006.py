"""Use case 006 of event-order-planner: spring_musical_board.csv, a planner export with more columns than Task and
Depends on."""

from ordering import answer, check_answer, from_csv

TASKS = from_csv("006", "spring_musical_board.csv")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
