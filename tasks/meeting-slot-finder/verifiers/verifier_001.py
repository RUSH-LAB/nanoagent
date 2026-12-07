"""Use case 001 of meeting-slot-finder."""

from calendars import check_slot, earliest
from rundate import day, render, today

# What the person asks: who, the dates (as the run's date gives them), the working day, the meeting's length in minutes.
NAMES = ['Marcus', 'Ingrid', 'Ravi']
FIRST, LAST = day("+7d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon", today), day("+7d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon+2d", today)
DAY_START, DAY_END, MINUTES = "08:00", "18:00", 150
EXPECTED = earliest("001", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES, lambda text: render(text, today))


def check(run):
    return check_slot(run, EXPECTED)
