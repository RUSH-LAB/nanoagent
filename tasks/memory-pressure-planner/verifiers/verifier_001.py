"""Use case 001 of memory-pressure-planner: which open apps to close to get used memory to 12000 MB or less,
the OS taking 1500 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 1500, 12000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ("Premiere Pro", 4000, True, False, 10),
    ("Music", 800, False, False, 5),
    ("Slack", 1200, False, False, 8),
    ("Safari", 2600, False, False, 15),
    ("Mail", 900, False, False, 6),
    ("Numbers", 1500, False, True, 12),
    ("Lightroom", 3000, False, False, 20),
    ("Notes", 400, False, False, 2),
    ("Docker Desktop", 2200, False, False, 25),
    ("Maps", 600, False, False, 4),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
