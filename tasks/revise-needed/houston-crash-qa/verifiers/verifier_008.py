"""Use case 008 of houston-crash-qa: Median vehicles in a serious crash on I-610 (even count: mean of the middle two)"""

from ask import answer, check_answer

# The question the prompt asks, in the student's words.
EXPECTED = answer("008", "loop_610_review_export.csv", "I610_SERIOUS_MEDIAN_VEHICLES")


def check(run):
    return check_answer(run, EXPECTED)
