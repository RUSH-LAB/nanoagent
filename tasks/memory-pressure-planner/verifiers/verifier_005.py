"""Use case 005 of memory-pressure-planner: which open apps to close to get used memory to 7000 MB or less,
the OS taking 3000 MB."""

from apps import apps_of, check_answer, listed_from_files, solve

OS_MB, TARGET_MB = 3000, 7000  # as the prompt says
# The open apps from the case's process export and reopen-time notes, with the app in use and those with unsaved work
# as the prompt says.
APPS = listed_from_files("005", "processes.csv", in_use='Blender', unsaved={'Krita'})
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
