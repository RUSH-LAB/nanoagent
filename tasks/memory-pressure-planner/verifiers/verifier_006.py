"""Use case 006 of memory-pressure-planner: which open apps to close to get used memory to 12000 MB or less,
the OS taking 4200 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 4200, 12000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ('Xcode', 4800, True, False, 40),
    ('Simulator', 2600, False, False, 18),
    ('Slack', 900, False, False, 6),
    ('Spotify', 500, False, False, 4),
    ('Figma', 1700, False, True, 12),
    ('Safari', 1300, False, False, 7),
    ('Docker', 2200, False, False, 25),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
