"""Use case 002 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "002/spring_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed.
COURSES = ['COMP 321', 'COMP 301', 'MATH 355']
COMPLETED = ['COMP 140', 'COMP 182', 'COMP 215', 'MATH 212']
EXPECTED = plan(LISTING, COURSES, COMPLETED)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED)
