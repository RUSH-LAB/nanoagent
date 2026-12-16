from datetime import date

from slots import calendar_answer, check_answer

EXPECTED = calendar_answer(
    "009",
    ["studio.csv","stage-manager.csv"],
    date(2027, 5, 14),
    ["11:20","18:20"],
    50,
    30,
)


def check(run):
    return check_answer(run, EXPECTED)
