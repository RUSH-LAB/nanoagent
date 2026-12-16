"""Use case 006 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "006/fall_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed, the most credits they will take.
COURSES = ['COMP 301', 'CAAM 334', 'STAT 310', 'MATH 355', 'ECON 200', 'LING 200']
COMPLETED = ['COMP 140', 'COMP 182', 'COMP 215', 'MATH 101', 'MATH 102', 'MATH 212', 'ECON 100']
MAX_CREDITS = 18  # the most credits the student will take
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
