"""Use case 004 of memory-pressure-planner: which apps of its apps.csv to close to get used memory to
10000 MB or less, the OS taking 2000 MB."""

from apps import check_answer, solve

OS_MB, TARGET_MB = 2000, 10000  # as the prompt says
EXPECTED = solve("004", OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, "004", OS_MB, TARGET_MB)
