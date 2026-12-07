"""Use case 003 of keyword-rubric: every answer's score under the rubric the prompt gives."""

from grades import check_answer, lines, rubric

# The answers, as the prompt gives them.
ANSWERS = [
    ('s1', 'A stack is LIFO: last  in,\nfirst out. The Call Stack keeps local variables.'),
    ('s2', "The call-stack stores each frame's return address, and too deep gives you a stack-overflow."),
    ('s3', 'call_stack holds local_variables. Deep recursion causes StackOverflow.'),
    ('s4', 'Last in first out. Frames on the call stack hold the return address and local variables, and too much recursion gives a stack overflow.'),
    ('s5', 'Whatever went in last comes first out. The call stack has the return address of each call.'),
]
# The rubric, as the prompt gives it.
RUBRIC = rubric([["last in", "first out"], "lifo"], ["call stack"], ["return address", "local variables"], ["stack overflow"])
EXPECTED = lines(ANSWERS, RUBRIC)


def check(run):
    return check_answer(run, EXPECTED)
