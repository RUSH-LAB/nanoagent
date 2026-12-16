"""Use case 008 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "008/fall_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed, the most credits they will take.
COURSES = ['COMP 382', 'MATH 212', 'PHYS 101', 'SOCI 101']
COMPLETED = ['COMP 140', 'COMP 182', 'MATH 101', 'MATH 102']
MAX_CREDITS = 18  # the most credits the student will take
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
