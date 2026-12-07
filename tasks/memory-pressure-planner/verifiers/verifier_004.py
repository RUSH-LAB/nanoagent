"""Use case 004 of memory-pressure-planner: which open apps to close to get used memory to 10000 MB or less,
the OS taking 2000 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 2000, 10000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ("Word", 2600, False, True, 3),
    ("Excel", 1900, False, False, 11),
    ("Teams", 1500, False, False, 14),
    ("Outlook", 1200, False, False, 8),
    ("Edge", 2300, True, False, 5),
    ("OneNote", 600, False, False, 3),
    ("Photoshop", 2100, False, False, 22),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
