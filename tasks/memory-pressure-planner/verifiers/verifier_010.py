"""Use case 010 of memory-pressure-planner: which open apps to close to get used memory to 24000 MB or less,
the OS taking 6000 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 6000, 24000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ('Unity', 7800, True, False, 60),
    ('Rider', 3400, False, False, 30),
    ('Chrome', 4300, False, False, 10),
    ('Discord', 1100, False, False, 7),
    ('OBS', 1600, False, False, 9),
    ('Spotify', 700, False, False, 5),
    ('Photoshop', 2900, False, True, 25),
    ('Blender', 3600, False, False, 28),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
