"""Use case 005 of houston-crash-qa: How many people were injured in total in crashes involving 3 or more vehicles?"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("005", "crashes_2024.csv", "BIG_CRASH_INJURIES")


def check(run):
    return check_answer(run, EXPECTED)
