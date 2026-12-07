"""The student's date arithmetic and regime lookup (world.py), with its regime table (data/regimes.json)."""

import re

DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
FIRST_COVERED_DATE = "2024-01-01"  # the regime table starts here; earlier dates are out of scope
# Business class needs scheduled one-way minutes over business_over_minutes; the POV rate is tenths of a cent a mile.
REGIMES = {
    "R2024": {"regime_id": "R2024", "effective_from": "2024-01-01", "effective_to": "2024-12-31",
              "business_over_minutes": 840, "pov_rate_tenth_cents": 670},
    "R2025": {"regime_id": "R2025", "effective_from": "2025-01-01", "effective_to": "2025-12-31",
              "business_over_minutes": 480, "pov_rate_tenth_cents": 700},
    "R2026A": {"regime_id": "R2026A", "effective_from": "2026-01-01", "effective_to": "2026-06-30",
               "business_over_minutes": 480, "pov_rate_tenth_cents": 725},
    "R2026B": {"regime_id": "R2026B", "effective_from": "2026-07-01", "effective_to": None,
               "business_over_minutes": 480, "pov_rate_tenth_cents": 760},
}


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


def is_before(first, second):
    """Date ``first`` is a strictly earlier calendar day than date ``second``."""
    return day_number(first) < day_number(second)


def regime_on(world, date):
    """The regime record in effect on ``date``: effective_from <= date <= effective_to (null: open-ended)."""
    if is_before(date, FIRST_COVERED_DATE):
        raise ValueError(f"{date} is before {FIRST_COVERED_DATE}, where the regime table starts")
    day = day_number(date)
    found = [
        regime
        for regime in world["regimes"].values()
        if day_number(regime["effective_from"]) <= day
        and (regime["effective_to"] is None or day <= day_number(regime["effective_to"]))
    ]
    if len(found) != 1:
        raise ValueError(f"{date} falls in {len(found)} regimes, not exactly one")
    return found[0]
