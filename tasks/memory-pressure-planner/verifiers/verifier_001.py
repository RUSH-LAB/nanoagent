"""Use case 001 of memory-pressure-planner: which apps of its apps.csv to close to get used memory to
12000 MB or less, the OS taking 1500 MB."""

from apps import check_answer, solve

OS_MB, TARGET_MB = 1500, 12000  # as the prompt says
EXPECTED = solve("001", OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, "001", OS_MB, TARGET_MB)
