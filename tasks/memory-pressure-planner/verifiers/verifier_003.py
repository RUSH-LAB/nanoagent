"""Use case 003 of memory-pressure-planner: which open apps to close to get used memory to 8000 MB or less,
the OS taking 1800 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 1800, 8000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ("Terminal", 300, True, False, 1),
    ("Firefox", 2100, False, False, 7),
    ("Zoom", 800, False, False, 10),
    ("Calendar", 200, False, False, 2),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
