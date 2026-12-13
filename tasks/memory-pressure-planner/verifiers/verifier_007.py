"""Use case 007 of memory-pressure-planner: which open apps to close to get used memory to 9000 MB or less,
the OS taking 2500 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 2500, 9000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ('VS Code', 1600, True, False, 6),
    ('Chrome', 3100, False, False, 9),
    ('Zoom', 800, False, False, 5),
    ('Postman', 700, False, False, 4),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
