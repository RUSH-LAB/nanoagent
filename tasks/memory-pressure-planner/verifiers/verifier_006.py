"""Use case 006 of memory-pressure-planner: which open apps to close to get used memory to 12000 MB or less,
the OS taking 4200 MB."""

from apps import apps_of, check_answer, listed_from_files, solve

OS_MB, TARGET_MB = 4200, 12000  # as the prompt says
# The open apps from the case's process export and reopen-time notes, with the app in use and those with unsaved work
# as the prompt says.
APPS = listed_from_files("006", "activity_monitor.csv", in_use='Xcode', unsaved={'Figma'})
EXPECTED = solve(apps_of(APPS), OS_MB, TARGET_MB)[2]


def check(run):
    return check_answer(run, APPS, OS_MB, TARGET_MB)
