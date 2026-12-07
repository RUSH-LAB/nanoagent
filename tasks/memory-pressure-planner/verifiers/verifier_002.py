"""Use case 002 of memory-pressure-planner: which apps of its apps.csv to close to get used memory to
9000 MB or less, the OS taking 2200 MB."""

from apps import check_answer, solve

OS_MB, TARGET_MB = 2200, 9000  # as the prompt says
EXPECTED = solve("002", OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, "002", OS_MB, TARGET_MB)
