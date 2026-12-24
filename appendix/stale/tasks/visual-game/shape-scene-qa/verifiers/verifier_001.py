"""Use case 001 of shape-scene-qa: scene-03: circles left of the green square."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("count", ("any", "any", "circle"), "left_of", ("any", "green", "square"))
EXPECTED = expected("001", "worksheet.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
