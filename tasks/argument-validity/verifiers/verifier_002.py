"""Use case 002 of argument-validity: the school handbook's "outdoors unless it's raining"."""

from validity import answer, check_answer

ARGUMENTS = [
    (
        {"O": "recess is held outdoors", "R": "it is raining"},
        [
            ("recess is held outdoors unless it's raining", "not R -> O"),
            ("on Tuesday it was raining", "R"),
        ],
        ("recess wasn't outdoors that day", "not O"),
    ),
]
EXPECTED = answer(ARGUMENTS)


def check(run):
    return check_answer(run, EXPECTED)
