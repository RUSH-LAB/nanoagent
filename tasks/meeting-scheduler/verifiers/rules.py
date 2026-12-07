"""The rules a week's schedule must keep (the student's src/plugin/week.py: its constants, starts, fitting and
violations; its seeded generator is in the taskgen folder, which wrote each case's files)."""

DAYS = ("mon", "tue", "wed", "thu", "fri")
FIRST_HOUR = 9
END_HOUR = 17
RULES = (
    ("known-meeting", "Every placement names a meeting of this week"),
    ("once", "Each meeting is placed at most once"),
    ("working-hours", "Each meeting starts at 9 or later and ends by 17"),
    ("fixed-day", "A meeting with a day is held on that day"),
    ("room-capacity", "Each meeting's room holds at least its min_capacity"),
    ("attendees-free", "Every attendee is free for every hour of the meeting"),
    ("attendee-overlap", "No two meetings that share an attendee overlap"),
    ("room-overlap", "No two meetings in the same room overlap"),
)


def starts(meeting: dict, busy: dict) -> dict[str, list[int]]:
    """Each allowed day's start hours at which every attendee is free for all the meeting's hours and it
    ends by END_HOUR; days with none left out."""
    out = {}
    for day in DAYS:
        if meeting["day"] is not None and meeting["day"] != day:
            continue
        hours = [
            start
            for start in range(FIRST_HOUR, END_HOUR - meeting["hours"] + 1)
            if not any(
                hour in busy[person].get(day, [])
                for person in meeting["attendees"]
                for hour in range(start, start + meeting["hours"])
            )
        ]
        if hours:
            out[day] = hours
    return out


def fitting(meeting: dict, capacities: dict[str, int]) -> list[str]:
    return [room for room in capacities if capacities[room] >= meeting["min_capacity"]]


def _span(start: int, hours: int) -> str:
    return f"from {start} to {start + hours}"


def _hours(hours) -> str:
    return ", ".join(str(hour) for hour in sorted(hours))


def violations(week: dict, placements: list[dict]) -> list[tuple[str, str]]:
    """Every rule the placements break, as (rule id, what is wrong), in RULES order then placement order.

    ``placements`` are plain {meeting, day, start, room}. A meeting placed more than once is judged by its
    first placement for every later rule; a placement naming no meeting of the week is judged by no other.
    """
    meetings = {meeting["meeting"]: meeting for meeting in week["meetings"]}
    capacities = {room["room"]: room["capacity"] for room in week["rooms"]}
    found: dict[str, list[str]] = {rule: [] for rule, _ in RULES}
    seen: dict[str, int] = {}
    kept = []
    for placement in placements:
        name = placement["meeting"]
        if name not in meetings:
            found["known-meeting"].append(f"{name} is not a meeting of this week")
            continue
        seen[name] = seen.get(name, 0) + 1
        if seen[name] == 2:
            found["once"].append(f"{name} is placed {sum(p['meeting'] == name for p in placements)} times")
        if seen[name] == 1:
            kept.append(placement)
    for placement in kept:
        name, day, start, room = placement["meeting"], placement["day"], placement["start"], placement["room"]
        meeting = meetings[name]
        hours = meeting["hours"]
        if start < FIRST_HOUR:
            found["working-hours"].append(f"{name} starts at {start}: the day runs from 9 to 17")
        elif start + hours > END_HOUR:
            found["working-hours"].append(
                f"{name} runs {hours}h: starting at {start} it ends at {start + hours}, after 17"
            )
        if meeting["day"] is not None and day != meeting["day"]:
            found["fixed-day"].append(f"{name} must be on {meeting['day']}, not {day}")
        if capacities[room] < meeting["min_capacity"]:
            found["room-capacity"].append(
                f"{name} needs a room for {meeting['min_capacity']}; {room} holds {capacities[room]}"
            )
        taken = set(range(start, start + hours))
        busy = [
            f"{person} is busy at {_hours(taken & set(week['busy'].get(person, {}).get(day, [])))}"
            for person in meeting["attendees"]
            if taken & set(week["busy"].get(person, {}).get(day, []))
        ]
        if busy:
            found["attendees-free"].append(f"{name} on {day} {_span(start, hours)}: " + "; ".join(busy))
    for first, one in enumerate(kept):
        for two in kept[first + 1 :]:
            if one["day"] != two["day"]:
                continue
            a, b = meetings[one["meeting"]], meetings[two["meeting"]]
            common = set(range(one["start"], one["start"] + a["hours"])) & set(
                range(two["start"], two["start"] + b["hours"])
            )
            if not common:
                continue
            shared = [person for person in a["attendees"] if person in b["attendees"]]
            where = f"on {one['day']} at {_hours(common)}"
            if shared:
                found["attendee-overlap"].append(
                    f"{one['meeting']} and {two['meeting']} overlap {where} and share {', '.join(shared)}"
                )
            if one["room"] == two["room"]:
                found["room-overlap"].append(f"{one['meeting']} and {two['meeting']} are both in {one['room']} {where}")
    return [(rule, text) for rule, _ in RULES for text in found[rule]]


def number(meeting: str) -> int:
    return int(meeting[1:])
