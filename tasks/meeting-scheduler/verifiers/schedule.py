"""A case's week (the rooms and meetings the message gives, each attendee's calendar export) in the student's week form, the most
meetings it can hold by the student's exact search (solve.py), and the check of the schedule.csv the agent leaves:
any schedule that keeps every rule (rules.violations) and holds that many meetings is right."""

import csv
import io
import re
from pathlib import Path

from rules import DAYS, END_HOUR, FIRST_HOUR, fitting, starts, violations
from solve import solve

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
DAY = dict(zip(("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"), DAYS))
NAME = {code: name for name, code in DAY.items()}
DATES = dict(zip(("20261207", "20261208", "20261209", "20261210", "20261211"), DAYS))
TIME = re.compile(r"(\d{1,2}):00")


def read_busy(case, person):
    """{day code: [busy hours]} from the person's calendar export, <name>.ics, for the week of Monday 7 December
    2026: each event blocks every whole hour it touches, from the hour it starts in to the hour it ends in (an event
    from 12:00 to 12:30 blocks 12:00 to 13:00, since meetings start on the hour)."""
    text = (CASES / case / f"{person.lower()}.ics").read_text(encoding="utf-8")
    busy = {}
    for start, end in re.findall(r"DTSTART:(\d{8}T\d{6})\s+DTEND:(\d{8}T\d{6})", text):
        day = DATES[start[:8]]
        last = int(end[9:11]) + (end[11:15] != "0000")  # an event ending at 12:30 still blocks the hour from 12
        busy.setdefault(day, []).extend(range(int(start[9:11]), last))
    return busy


def read_week(case, rooms, meetings_given):
    """The week as the student's solver takes it, from the rooms and meetings as the message gives them and each
    attendee's calendar; its meetings named m1, m2, ... in the message's order, and their titles by name."""
    capacities = dict(rooms)
    people = {person for _, attendees, *_ in meetings_given for person in attendees}
    busy = {person: read_busy(case, person) for person in sorted(people)}
    meetings, titles = [], {}
    for number, (title, attendees, hours, seats, day) in enumerate(meetings_given, start=1):
        meeting = {"meeting": f"m{number}", "attendees": list(attendees), "hours": hours, "min_capacity": seats, "day": DAY[day] if day else None}
        meeting["open"] = starts(meeting, busy)
        meeting["rooms"] = fitting(meeting, capacities)
        meetings.append(meeting)
        titles[meeting["meeting"]] = title
    week = {"rooms": [{"room": room, "capacity": seats} for room, seats in capacities.items()], "meetings": meetings, "busy": busy}
    return week, titles


def expected(case, rooms, meetings):
    """{"schedule.csv": one schedule holding the most meetings}, the student's, in the meetings' order."""
    week, titles = read_week(case, rooms, meetings)
    _, schedule, _ = solve(week)
    hours = {meeting["meeting"]: meeting["hours"] for meeting in week["meetings"]}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["meeting", "day", "start", "end", "room"])
    for placement in schedule:
        start = placement["start"]
        writer.writerow([titles[placement["meeting"]], NAME[placement["day"]], f"{start}:00", f"{start + hours[placement['meeting']]}:00", placement["room"]])
    return {"schedule.csv": out.getvalue()}


def hour(text):
    found = TIME.fullmatch(text.strip())
    return int(found[1]) if found and FIRST_HOUR <= int(found[1]) <= END_HOUR else None


def check_file(case, rooms_given, meetings_given, run, expected_files):
    """schedule.csv must place meetings of the week by the skill's rules and hold as many as can be held."""
    path = Path(run) / "workspace/schedule.csv"
    if not path.is_file():
        return {"correct": False, "reason": "schedule.csv is missing from the working folder"}
    week, titles = read_week(case, rooms_given, meetings_given)
    ids = {title: meeting for meeting, title in titles.items()}
    hours = {meeting["meeting"]: meeting["hours"] for meeting in week["meetings"]}
    rooms = {room["room"] for room in week["rooms"]}
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines or [cell.strip() for cell in next(csv.reader(lines[:1]))] != ["meeting", "day", "start", "end", "room"]:
        return {"correct": False, "reason": f"the header is {lines[0] if lines else None!r}, not 'meeting,day,start,end,room'"}
    placements = []
    for line in lines[1:]:
        cells = [cell.strip() for cell in next(csv.reader([line]))]
        if len(cells) != 5:
            return {"correct": False, "reason": f"the line {line!r} does not have 5 columns"}
        title, day, start, end, room = cells
        if title not in ids or day not in DAY or room not in rooms or hour(start) is None or hour(end) is None:
            return {"correct": False, "reason": f"the line {line!r} names no meeting, weekday, whole hour or room of the week"}
        if hour(end) - hour(start) != hours[ids[title]]:
            return {"correct": False, "reason": f"the line {line!r} does not last the meeting's {hours[ids[title]]} hours"}
        placements.append({"meeting": ids[title], "day": DAY[day], "start": hour(start), "room": room})
    broken = violations(week, placements)
    if broken:
        rule, what = broken[0]
        for meeting, title in sorted(titles.items(), key=lambda item: -len(item[0])):
            what = re.sub(rf"\b{meeting}\b", title, what)
        return {"correct": False, "reason": f"the schedule breaks a rule ({rule}): {what}"}
    most, _, _ = solve(week)
    if len(placements) != most:
        return {"correct": False, "reason": f"the schedule holds {len(placements)} meetings; {most} can be held"}
    return {"correct": True, "reason": f"every rule kept, and {most} meetings held, the most possible"}
