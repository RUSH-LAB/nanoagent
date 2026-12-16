from datetime import date

from slots import calendar_answer, check_answer

EXPECTED = calendar_answer(
    "006",
    ["lead-calendar.csv","training-room.csv"],
    date(2027, 2, 18),
    ["08:10","17:10"],
    45,
    20,
)


def check(run):
    return check_answer(run, EXPECTED)
