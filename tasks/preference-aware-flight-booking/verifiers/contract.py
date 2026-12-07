"""The student's contract.py, cut to the types the copied rules use."""

from enum import Enum


class SeatType(Enum):
    """A seat type that may be open on a flight; MIDDLE meets no seat preference."""

    WINDOW = "WINDOW"
    AISLE = "AISLE"
    MIDDLE = "MIDDLE"


class TimeOfDay(Enum):
    """DAY: the first flight leaves 06:00-20:55 local time at the origin. RED_EYE: it leaves 21:00-23:55."""

    DAY = "DAY"
    RED_EYE = "RED_EYE"


class StopPreference(Enum):
    """NONSTOP: no stop. CONNECTING: one connection or more."""

    NONSTOP = "NONSTOP"
    CONNECTING = "CONNECTING"
