"""The student's date and minute arithmetic (world.py, the two functions rules.py and the trip length need)."""

import re

DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
LOCAL_STAMP = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def day_number(text):
    """Days from 1970-01-01 to the date YYYY-MM-DD; ValueError for anything but a real calendar date."""
    match = DATE.fullmatch(text) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f"{text!r} is not a YYYY-MM-DD date")
    year, month, day = (int(part) for part in match.groups())
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    if not 1 <= month <= 12 or not 1 <= day <= MONTH_DAYS[month - 1] + (month == 2 and leap):
        raise ValueError(f"{text!r} is not a calendar date")
    shifted = year - (month <= 2)  # Howard Hinnant's days_from_civil
    era = shifted // 400
    year_of_era = shifted - era * 400
    day_of_year = (153 * ((month + 9) % 12) + 2) // 5 + day - 1
    return era * 146097 + year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year - 719468


def local_minutes(text):
    """Minutes since 1970-01-01T00:00 of a local stamp YYYY-MM-DDTHH:MM (one timezone, no DST change)."""
    match = LOCAL_STAMP.fullmatch(text) if isinstance(text, str) else None
    if match is None:
        raise ValueError(f"{text!r} is not a local stamp YYYY-MM-DDTHH:MM")
    date, hour, minute = match.groups()
    if int(hour) > 23 or int(minute) > 59:
        raise ValueError(f"{text!r} is not a time of day")
    return day_number(date) * 1440 + int(hour) * 60 + int(minute)
