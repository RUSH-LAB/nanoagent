"""Use case 005 of memory-pressure-planner: which apps of its apps.csv to close to get used memory to
7000 MB or less, the OS taking 3000 MB."""

from apps import check_answer, solve

OS_MB, TARGET_MB = 3000, 7000  # as the prompt says
EXPECTED = solve("005", OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, "005", OS_MB, TARGET_MB)
