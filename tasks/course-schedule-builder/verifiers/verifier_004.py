"""Use case 004 of course-schedule-builder."""

from plan import check_plan, plan

LISTING = "004/spring_2027_schedule.csv"
# What the student says: the courses they want, the courses they have completed.
COURSES = ['COMP 310', 'COMP 382', 'ELEC 220', 'BIOS 201', 'HIST 117']
COMPLETED = ['COMP 140', 'COMP 182', 'COMP 215', 'MATH 212']
EXPECTED = plan(LISTING, COURSES, COMPLETED)


def check(run):
    return check_plan(run, EXPECTED, LISTING, COURSES, COMPLETED)
