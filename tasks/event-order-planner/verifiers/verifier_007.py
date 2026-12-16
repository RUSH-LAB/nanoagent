"""Use case 007 of event-order-planner: fun_run_tasks.csv, where one task is listed as depending on itself."""

from ordering import answer, check_answer, from_csv

TASKS = from_csv("007", "fun_run_tasks.csv")
EXPECTED = answer(TASKS)


def check(run):
    return check_answer(run, TASKS, EXPECTED)
