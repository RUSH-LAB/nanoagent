"""Use case 009 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "009/spring_2028_schedule.csv"
# What the student says: the courses they want, the courses they have completed, the most credits they will take.
COURSES = ['COMP 321', 'DSCI 301', 'MATH 355', 'ENGL 272']
COMPLETED = ['COMP 140', 'COMP 182', 'COMP 215', 'DSCI 101', 'MATH 101', 'MATH 102', 'MATH 212']
MAX_CREDITS = 14  # the most credits the student will take
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
