"""Use case 008 of shape-scene-qa: scene-38: the size of the circle nearest the red triangle."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("size", ("any", "any", "circle"), "nearest_to", ("small", "red", "triangle"))
EXPECTED = expected("008", "puzzle.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
