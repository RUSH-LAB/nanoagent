"""Use case 007 of shape-scene-qa: scene-30: the color of the circle nearest the small purple circle, which is never its own target."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("color", ("any", "any", "circle"), "nearest_to", ("small", "purple", "circle"))
EXPECTED = expected("007", "IMG_3107.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
