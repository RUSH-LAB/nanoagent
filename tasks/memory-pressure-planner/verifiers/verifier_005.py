"""Use case 005 of memory-pressure-planner: which open apps to close to get used memory to 7000 MB or less,
the OS taking 3000 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 3000, 7000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ("Blender", 5200, True, False, 35),
    ("Krita", 1800, False, True, 9),
    ("Discord", 700, False, False, 8),
    ("Steam", 900, False, False, 20),
    ("Chrome", 1100, False, False, 5),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
