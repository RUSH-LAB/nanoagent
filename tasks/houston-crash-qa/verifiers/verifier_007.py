"""Use case 007 of houston-crash-qa: How many people were hurt in BW-8 fog crashes with 3 or more vehicles? (a sum of injuries, not a count of crashes)"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("007", "winter_2024_25_crashes.csv", "BW8_FOG_BIG_INJURED")


def check(run):
    return check_answer(run, EXPECTED)
