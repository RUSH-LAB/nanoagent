"""Use case 009 of memory-pressure-planner: which open apps to close to get used memory to 6000 MB or less,
the OS taking 1800 MB."""

from apps import check_answer, solve, apps_of

OS_MB, TARGET_MB = 1800, 6000  # as the prompt says
# The open apps as the prompt lists them: (name, MB, in use, unsaved work, seconds to reopen).
APPS = [
    ('Firefox', 1450, False, False, 14),
    ('Thunderbird', 650, False, False, 7),
    ('LibreOffice Calc', 950, True, False, 9),
    ('GIMP', 1250, False, False, 11),
    ('Signal', 400, False, False, 3),
    ('VLC', 300, False, False, 2),
    ('Obsidian', 550, False, True, 4),
]
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
