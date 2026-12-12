"""Use case 006 of shape-scene-qa: scene-06: triangles below the large green square, one of them far off to the right."""

from scene import check_answer, expected, question

# The question the message asks.
QUESTION = question("count", ("any", "any", "triangle"), "below", ("large", "green", "square"))
EXPECTED = expected("006", "homework.png", QUESTION)


def check(run):
    return check_answer(run, EXPECTED)
