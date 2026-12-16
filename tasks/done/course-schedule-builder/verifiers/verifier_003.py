"""Use case 003 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "003/spring_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed.
COURSES = ['COMP 182', 'DSCI 101', 'MUSI 100', 'ECON 100']
COMPLETED = ['COMP 140']
EXPECTED = plan(LISTING, COURSES, COMPLETED)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED)
