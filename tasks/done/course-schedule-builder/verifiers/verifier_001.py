"""Use case 001 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "001/spring_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed.
COURSES = ['COMP 215', 'MATH 355', 'PHYS 101', 'DSCI 101']
COMPLETED = ['COMP 140', 'COMP 182', 'MATH 212']
EXPECTED = plan(LISTING, COURSES, COMPLETED)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED)
