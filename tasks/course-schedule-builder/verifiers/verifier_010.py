"""Use case 010 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "010/fall_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed, the most credits they will take.
COURSES = ['CHEM 122', 'BIOS 202', 'PHYS 102', 'STAT 315', 'SPAN 141']
COMPLETED = ['CHEM 121', 'BIOS 201', 'PHYS 101', 'MATH 102']
MAX_CREDITS = 18  # the most credits the student will take
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
