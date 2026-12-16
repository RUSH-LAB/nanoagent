"""Use case 003 of shape-scene-qa: scene-19: is there a yellow shape right of the purple circle."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("exists", ("any", "yellow", "any"), "right_of", ("any", "purple", "circle"))
EXPECTED = expected("003", "picture.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
