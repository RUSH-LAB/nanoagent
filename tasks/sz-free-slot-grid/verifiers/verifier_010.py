from datetime import date

from slots import calendar_answer, check_answer

EXPECTED = calendar_answer(
    "010",
    ["conference-room.csv","delivery-lead.csv","partner-lead.csv"],
    date(2027, 6, 16),
    ["08:35","13:05"],
    20,
    10,
)


def check(run):
    return check_answer(run, EXPECTED)
