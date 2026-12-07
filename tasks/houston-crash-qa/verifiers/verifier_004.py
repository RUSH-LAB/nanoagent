"""Use case 004 of houston-crash-qa: What was the median hour of the day of crashes on BW-8?"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("004", "bw8_study_export.csv", "BW8_MEDIAN_HOUR")


def check(run):
    return check_answer(run, EXPECTED)
