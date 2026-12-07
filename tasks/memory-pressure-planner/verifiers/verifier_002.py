"""Use case 002 of memory-pressure-planner: which open apps to close to get used memory to 9000 MB or less,
the OS taking 2200 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 2200, 9000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ("Xcode", 3100, True, False, 40),
    ("Simulator", 2400, False, False, 30),
    ("Slack", 900, False, False, 9),
    ("Safari", 1300, False, False, 6),
    ("Spotify", 500, False, False, 4),
    ("Preview", 700, False, False, 2),
    ("Figma", 1100, False, False, 12),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
