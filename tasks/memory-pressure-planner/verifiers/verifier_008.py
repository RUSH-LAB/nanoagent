"""Use case 008 of memory-pressure-planner: which open apps to close to get used memory to 8000 MB or less,
the OS taking 3500 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 3500, 8000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ('Premiere Pro', 6100, True, False, 50),
    ('After Effects', 3900, False, True, 45),
    ('Media Encoder', 1500, False, False, 15),
    ('Bridge', 900, False, False, 10),
    ('Chrome', 1200, False, False, 6),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
