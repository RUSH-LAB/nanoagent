"""Use case 010 of shape-scene-qa: scene-22: large shapes left of the small gray circle, however far above or below it, not the 3 suggested."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("count", ("large", "any", "any"), "left_of", ("small", "gray", "circle"))
EXPECTED = expected("010", "activity_page.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
