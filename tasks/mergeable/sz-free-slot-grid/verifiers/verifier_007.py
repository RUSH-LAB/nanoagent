from datetime import date

from slots import calendar_answer, check_answer

EXPECTED = calendar_answer(
    "007",
    ["microscopy-bookings.csv","operator-rota.csv"],
    date(2027, 3, 9),
    ["07:50","15:50"],
    35,
    15,
)


def check(run):
    return check_answer(run, EXPECTED)
