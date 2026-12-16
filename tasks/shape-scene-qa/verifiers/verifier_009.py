"""Use case 009 of shape-scene-qa: scene-14: is there anything blue below the yellow triangle, no."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("exists", ("any", "blue", "any"), "below", ("small", "yellow", "triangle"))
EXPECTED = expected("009", "sheet.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
