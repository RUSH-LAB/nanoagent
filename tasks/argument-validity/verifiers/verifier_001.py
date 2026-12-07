"""Use case 001 of argument-validity: voting, registration and the form, a chain of "only if"."""

from validity import answer, check_answer

ARGUMENTS = [
    (
        {"V": "Dana can vote", "R": "Dana is registered", "F": "Dana sent in the form"},
        [
            ("you can vote only if you're registered", "V -> R"),
            ("you're registered only if you sent in the form", "R -> F"),
            ("Dana didn't send in the form", "not F"),
        ],
        ("Dana can't vote", "not V"),
    ),
]
EXPECTED = answer(ARGUMENTS)


def check(run):
    return check_answer(run, EXPECTED)
