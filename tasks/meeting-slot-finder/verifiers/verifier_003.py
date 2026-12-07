"""Use case 003 of meeting-slot-finder."""

from datetime import date

from calendars import check_slot, earliest

# What the person asks: who, the dates, the working day, the meeting's length in minutes.
NAMES = ['Sophie', 'Kwame', 'Lin']
FIRST, LAST = date(2027, 1, 11), date(2027, 1, 15)
DAY_START, DAY_END, MINUTES = "09:00", "17:00", 90
EXPECTED = earliest("003", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES)


def check(run):
    return check_slot(run, EXPECTED)
