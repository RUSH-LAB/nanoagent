"""The free slots a case's calendar export leaves in the watching hours its person states, for next week.

The calendar is read as the run gives it (its dates rendered from the run's date). Busy time is every timed
event that is not shown as free or cancelled; all-day events take no time. Watching hours are given per weekday
as (weekday, "HH:MM", "HH:MM"), an end at or before the start running past midnight. Slots come back as
(start, end) pairs of a weekday and a clock time ("Friday 23:35"), the form week.expected takes.
"""

from datetime import date, datetime, timedelta
from pathlib import Path

from rundate import day, render

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def next_monday(today: date) -> date:
    """The Monday of next week: the first Monday after today."""
    return day("+1d>mon", today)


def unfolded(text: str) -> list[str]:
    """The file's lines with folded continuations (a line starting with a space or tab) joined back on."""
    lines: list[str] = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and lines:
            lines[-1] += raw[1:]
        elif raw:
            lines.append(raw)
    return lines


def events(text: str) -> list[dict[str, str]]:
    """Each VEVENT as {property name: (parameters, value)}."""
    found, current = [], None
    for line in unfolded(text):
        if line == "BEGIN:VEVENT":
            current = {}
        elif line == "END:VEVENT":
            found.append(current)
            current = None
        elif current is not None:
            head, _, value = line.partition(":")
            name, *params = head.split(";")
            current[name.upper()] = (params, value)
    return found


def busy(text: str) -> list[tuple[datetime, datetime]]:
    """The timed, non-free, non-cancelled events' (start, end), in local time."""
    spans = []
    for event in events(text):
        if event.get("STATUS", ([], ""))[1].upper() == "CANCELLED":
            continue
        if event.get("TRANSP", ([], ""))[1].upper() == "TRANSPARENT":
            continue
        start_params, start = event["DTSTART"]
        if "VALUE=DATE" in start_params or "T" not in start:
            continue
        end = event["DTEND"][1]
        spans.append((datetime.strptime(start[:15], "%Y%m%dT%H%M%S"), datetime.strptime(end[:15], "%Y%m%dT%H%M%S")))
    return spans


def label(at: datetime, monday: date) -> str:
    offset = (at.date() - monday).days
    assert 0 <= offset <= 6, f"{at} falls outside next week"
    return f"{DAYS[offset]} {at:%H:%M}"


def slots(case: str, hours: list[tuple[str, str, str]], today: date) -> list[tuple[str, str]]:
    """The free slots of next week, in time order, as (start, end) labels."""
    monday = next_monday(today)
    taken = busy(render((FILES / case / "calendar.ics").read_text(encoding="utf-8"), today))
    found = []
    for weekday, begin, finish in hours:
        on = monday + timedelta(days=DAYS.index(weekday))
        start = datetime.combine(on, datetime.strptime(begin, "%H:%M").time())
        end = datetime.combine(on, datetime.strptime(finish, "%H:%M").time())
        if end <= start:
            end += timedelta(days=1)
        free = [(start, end)]
        for b_start, b_end in taken:
            free = [piece for a, z in free for piece in ((a, min(z, b_start)), (max(a, b_end), z)) if piece[0] < piece[1]]
        found += free
    found.sort()
    return [(label(a, monday), label(z, monday)) for a, z in found]
