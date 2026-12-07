"""Use case 005 of shape-scene-qa: scene-35: the shape of the gray object nearest the red circle."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("shape", ("any", "gray", "any"), "nearest_to", ("any", "red", "circle"))
EXPECTED = expected("005", "page7.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
