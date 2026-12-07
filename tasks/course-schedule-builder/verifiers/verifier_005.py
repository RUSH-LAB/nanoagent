"""Use case 005 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "005/spring_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed and the credit cap they state.
COURSES = ['COMP 215', 'ELEC 220', 'MATH 211', 'BIOS 201', 'CHEM 121', 'PSYC 101']
COMPLETED = ['COMP 140', 'COMP 182', 'MATH 212']
MAX_CREDITS = 21
EXPECTED = plan(LISTING, COURSES, COMPLETED, MAX_CREDITS)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED, MAX_CREDITS)
