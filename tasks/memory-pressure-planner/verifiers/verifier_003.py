"""Use case 003 of memory-pressure-planner: which apps of its apps.csv to close to get used memory to
8000 MB or less, the OS taking 1800 MB."""

from apps import check_answer, solve

OS_MB, TARGET_MB = 1800, 8000  # as the prompt says
EXPECTED = solve("003", OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, "003", OS_MB, TARGET_MB)
