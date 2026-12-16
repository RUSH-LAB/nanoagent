"""Use case 008 of meeting-slot-finder."""

from calendars import check_slot, earliest
from rundate import day, render, today

# What the person asks: who, the dates (as the run's date gives them), the working day, the meeting's length in minutes.
NAMES = ['Lena', 'Okonkwo', 'Rui']
FIRST, LAST = day("+7d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon+3d>work-3d>mon+4d>work-4d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon+3d>work-3d>mon+4d>work-4d>mon+2d", today), day("+7d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon+3d>work-3d>mon+4d>work-4d>mon>work>mon+1d>work-1d>mon+2d>work-2d>mon+3d>work-3d>mon+4d>work-4d>mon+4d", today)
DAY_START, DAY_END, MINUTES = "09:00", "17:00", 180
EXPECTED = earliest("008", NAMES, FIRST, LAST, DAY_START, DAY_END, MINUTES, lambda text: render(text, today))


def check(run):
    return check_slot(run, EXPECTED)
