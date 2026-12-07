"""Use case 004 of shape-scene-qa: scene-27: circles above the purple circle, none."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("count", ("any", "any", "circle"), "above", ("any", "purple", "circle"))
EXPECTED = expected("004", "IMG_2041.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
