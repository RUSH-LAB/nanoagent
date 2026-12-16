"""Use case 007 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "007/spring_2028_schedule.csv"
# What the student says: the courses they want, the courses they have completed, the most credits they will take.
COURSES = ['DSCI 301', 'STAT 405', 'COMP 440', 'PHIL 101']
COMPLETED = ['DSCI 101', 'STAT 310', 'COMP 140', 'COMP 182']
MAX_CREDITS = 18  # the most credits the student will take
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
