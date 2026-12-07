"""Use case 005 of meeting-slot-finder."""

from calendars import check_slot, earliest
from rundate import day, render, today

# What the person asks: who, the dates (as the run's date gives them), the working day, the meeting's length in minutes.
NAMES = ['Harold', 'Simone']
FIRST, LAST = day("+7d>mon>work>mon+1d>work-1d>mon>work>mon+1d>work-1d>mon", today), day("+7d>mon>work>mon+1d>work-1d>mon>work>mon+1d>work-1d>mon+1d", today)
DAY_START, DAY_END, MINUTES = "09:00", "17:00", 90
EXPECTED = earliest("005", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES, lambda text: render(text, today))


def check(run):
    return check_slot(run, EXPECTED)
