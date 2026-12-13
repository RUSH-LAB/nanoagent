"""Use case 009 of memory-pressure-planner: which open apps to close to get used memory to 6000 MB or less,
the OS taking 1800 MB."""

from apps import apps_of, check_answer, listed_from_files, solve

OS_MB, TARGET_MB = 1800, 6000  # as the prompt says
# The open apps from the case's process export and reopen-time notes, with the app in use and those with unsaved work
# as the prompt says.
APPS = listed_from_files("009", "processes.csv", in_use='LibreOffice Calc', unsaved={'Obsidian'})
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
