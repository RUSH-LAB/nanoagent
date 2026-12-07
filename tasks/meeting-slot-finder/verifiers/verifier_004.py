"""Use case 004 of meeting-slot-finder."""

from datetime import date

from calendars import check_slot, earliest

# What the person asks: who, the dates, the working day, the meeting's length in minutes.
NAMES = ['Beatriz', 'Nate', 'Yuki']
FIRST, LAST = date(2027, 1, 13), date(2027, 1, 14)
DAY_START, DAY_END, MINUTES = "08:30", "17:30", 120
EXPECTED = earliest("004", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES)


def check(run):
    return check_slot(run, EXPECTED)
