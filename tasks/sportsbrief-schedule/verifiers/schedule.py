"""What every sportsbrief-schedule verifier shares: the case's team calendar read as SKILL.md says (games are the
entries whose summary is "<visitor> at <home>", cancelled entries left out, each game dated by its start in the
calendar's X-WR-TIMEZONE), the stretch's games, back-to-backs, longest road trip and longest homestand written as the
skill's answer lines, and the reply's answer checked against them."""

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
START = re.compile(r"(\d{8})T(\d{6})Z")


def entries(text):
    """The calendar's own properties and each VEVENT's, as {name: value}, with folded lines joined."""
    lines = []
    for line in text.splitlines():
        if line[:1] in (" ", "\t") and lines:
            lines[-1] += line[1:]
        else:
            lines.append(line)
    calendar, events, event = {}, [], None
    for line in lines:
        if line == "BEGIN:VEVENT":
            event = {}
        elif line == "END:VEVENT":
            events.append(event)
            event = None
        elif ":" in line:
            name, value = line.split(":", 1)
            (calendar if event is None else event)[name.split(";")[0]] = value
    return calendar, events


def games(case, name):
    """The calendar's games in order of start: (local date, whether its team is at home)."""
    calendar, events = entries((FILES / case / name).read_text(encoding="utf-8"))
    zone = ZoneInfo(calendar["X-WR-TIMEZONE"])
    found = []
    for event in events:
        if event.get("STATUS") == "CANCELLED" or " at " not in event.get("SUMMARY", ""):
            continue
        day, clock = START.fullmatch(event["DTSTART"]).groups()
        start = datetime.strptime(day + clock, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        visitor, home = event["SUMMARY"].split(" at ", 1)
        found.append((start, visitor, home))
    (team,) = set.intersection(*({visitor, home} for _, visitor, home in found))  # the one team in every game
    return [(start.astimezone(zone).date(), home == team) for start, _, home in sorted(found)]


def written(day):
    return f"{MONTHS[day.month - 1]} {day.day}"


def longest(played, at_home):
    """The longest run of games all at home (or all away): the most games, then the earliest."""
    runs, run = [], []
    for day, home in played:
        if home == at_home:
            run.append(day)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    if not runs:
        return "none"
    best = max(runs, key=len)  # max keeps the first of equals, and the runs are in date order
    return f"{len(best)} game{'' if len(best) == 1 else 's'}, {written(best[0])} to {written(best[-1])}"


def answer(case, name, first=None, last=None):
    """EXPECTED: the answer lines for the games dated first to last, both included (the whole calendar when None)."""
    played = [(day, home) for day, home in games(case, name) if (first is None or day >= first) and (last is None or day <= last)]
    home = sum(at_home for _, at_home in played)
    pairs = [(a, b) for (a, _), (b, _) in zip(played, played[1:]) if b - a == timedelta(days=1)]
    return [
        f"Games: {len(played)} ({home} home, {len(played) - home} away)",
        f"Back-to-backs: {len(pairs)}",
        *(f"{written(a)}-{b.day if a.month == b.month else written(b)}" for a, b in pairs),
        f"Longest road trip: {longest(played, False)}",
        f"Longest homestand: {longest(played, True)}",
    ]


def check_answer(run, expected):
    entries_ = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries_ if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "the games, the back-to-backs, the longest road trip and the longest homestand are right"}
