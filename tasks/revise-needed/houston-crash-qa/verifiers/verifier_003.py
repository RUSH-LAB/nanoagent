"""Use case 003 of houston-crash-qa: Which hour of the day had the most crashes on weekends (Saturday and Sunday together)?"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("003", "crash_records.csv", "WEEKEND_HOUR")


def check(run):
    return check_answer(run, EXPECTED)
