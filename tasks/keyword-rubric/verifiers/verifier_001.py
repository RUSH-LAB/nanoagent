"""Use case 001 of keyword-rubric: every answer's score under the rubric the prompt gives."""

from grades import check_answer, lines, rubric

# The answers, as the prompt gives them.
ANSWERS = [
    ('Jordan', 'Each call gets pushed on the stack until we hit the base case.'),
    ('Priya', 'Recursion uses a stack. Calls push frames.'),
    ('Sam', 'The function calls itself until the base case returns.'),
    ('Lee', 'It stacks up calls and pushes them.'),
]
# The rubric, as the prompt gives it.
RUBRIC = rubric(["stack"], ["push", "pushed"], ["base case"])
EXPECTED = lines(ANSWERS, RUBRIC)


def check(run):
    return check_answer(run, EXPECTED)
