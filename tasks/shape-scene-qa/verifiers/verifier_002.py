"""Use case 002 of shape-scene-qa: scene-11: the color of the shape nearest the big yellow triangle."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("color", ("any", "any", "any"), "nearest_to", ("large", "yellow", "triangle"))
EXPECTED = expected("002", "shapes.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
