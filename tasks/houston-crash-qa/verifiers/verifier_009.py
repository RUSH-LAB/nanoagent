"""Use case 009 of houston-crash-qa: On which weekday do the most injury crashes happen on I-10? (a tie is answered with every tied day)"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("009", "harris_freeways_2024.csv", "I10_INJURY_WEEKDAY")


def check(run):
    return check_answer(run, EXPECTED)
