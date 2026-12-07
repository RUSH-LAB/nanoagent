"""Use case 001 of meeting-slot-finder."""

from datetime import date

from calendars import check_slot, earliest

# What the person asks: who, the dates, the working day, the meeting's length in minutes.
NAMES = ['Marcus', 'Ingrid', 'Ravi']
FIRST, LAST = date(2027, 1, 11), date(2027, 1, 13)
DAY_START, DAY_END, MINUTES = "08:00", "18:00", 150
EXPECTED = earliest("001", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES)


def check(run):
    return check_slot(run, EXPECTED)
