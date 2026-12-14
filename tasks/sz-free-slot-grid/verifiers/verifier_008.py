from datetime import date

from slots import calendar_answer, check_answer

EXPECTED = calendar_answer(
    "008",
    ["editor.csv","interpreter.csv","reviewer.csv"],
    date(2027, 4, 20),
    ["09:05","16:30"],
    30,
    25,
)


def check(run):
    return check_answer(run, EXPECTED)
