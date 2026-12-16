"""What every log-failure-detection verifier shares: the case's logs read into their events, the jobs its crontab starts,
the final status the events give each job, and the reply's lines checked."""

import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, time
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
KINDS = {'QUEUED': 'queued', 'START': 'running', 'ERROR': 'failed', 'SUCCESS': 'succeeded'}
FAIL = {'running', 'failed', 'missing'}
TIME = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"  # the only form of a log's times, in UTC
EVENT = re.compile(rf"({TIME}) seq=(\d+) job=(\S+) (QUEUED|START|ERROR|SUCCESS)")
NOTE = re.compile(rf"{TIME} (?!seq=|job=)\S")  # its writer follows the time, so an event it quotes is no event
# A crontab line: minute and hour one number each; day of the month, month and weekday a `*` or numbers and ranges.
NUMBERS = r"(\*|\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*)"
ENTRY = re.compile(rf"(\d+) (\d+) {NUMBERS} {NUMBERS} {NUMBERS} (?:run-job (\S+)|(?!run-job\b).+)")


@dataclass(frozen=True)
class Event:
    job_id: str
    timestamp: datetime
    sequence: int
    event: str


def replay(jobs, events):
    """Each job's final status: that of its latest event by timestamp, then by ``seq``, which other events may share."""
    if len(set(jobs)) != len(jobs):
        raise ValueError(f"a job is named twice: {jobs}")
    statuses = {}
    for job in jobs:
        mine = [e for e in events if e.job_id == job]
        latest = max(((e.timestamp, e.sequence) for e in mine), default=None)
        last = {e.event for e in mine if (e.timestamp, e.sequence) == latest}
        if len(last) > 1:
            raise ValueError(f"{job}'s latest event is not decided: {sorted(last)} share their timestamp and seq")
        statuses[job] = KINDS[last.pop()] if last else 'missing'
    return statuses


def read(case, log="scheduler.log"):
    """The events of one of the case's logs, whose lines read `<timestamp> seq=<n> job=<id> <EVENT>`. Other lines,
    such as worker notes, carry no event, but one with event fields that is neither an event nor a note is an error."""
    events = []
    for line in (FILES / case / log).read_text(encoding="utf-8").splitlines():
        if found := EVENT.fullmatch(line):
            stamp, seq, job, kind = found.groups()
            try:
                when = datetime.fromisoformat(stamp)
            except ValueError as error:
                raise ValueError(f"case {case}: {log} has an event at an impossible time, {error}: {line!r}") from error
            events.append(Event(job, when, int(seq), kind))
        elif ("seq=" in line or "job=" in line) and not NOTE.match(line):
            raise ValueError(f"case {case}: {log} has an event line in another form: {line!r}")
    return events


def merge(case, clocks):
    """The events of the logs in ``clocks``, one per machine, each log's times corrected by the timedelta it has there.
    Every log counts its own ``seq``, so a job with events of two logs in the same second is an error."""
    events, logs = [], {}
    for log, correction in clocks.items():
        for event in read(case, log):
            event = replace(event, timestamp=event.timestamp + correction)
            if logs.setdefault((event.job_id, event.timestamp), log) != log:
                raise ValueError(f"case {case}: {event.job_id} has events in two logs at {event.timestamp}")
            events.append(event)
    return events


def holds(field, value, low, high):
    """Whether a crontab field, `*` or numbers and ranges from ``low`` to ``high``, holds ``value``."""
    if field == "*":
        return True
    ranges = [[int(number) for number in part.split("-")] for part in field.split(",")]
    if any(not low <= part[0] <= part[-1] <= high for part in ranges):
        raise ValueError(f"the crontab field {field!r} does not fit {low} to {high}")
    return any(part[0] <= value <= part[-1] for part in ranges)


def due(case, day):
    """The jobs the case's crontab.txt starts on ``day``, in the order of its lines. Each line starts its job at one
    minute and may restrict the day of the month or the weekday, not both, which cron would take as either."""
    jobs = []
    for line in (FILES / case / "crontab.txt").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or line in ("CRON_TZ=UTC", 'MAILTO=""'):
            continue
        entry = ENTRY.fullmatch(line)
        if not entry or "*" not in entry.group(3, 5):
            raise ValueError(f"case {case}: crontab.txt has a line in another form: {line!r}")
        minute, hour, date, month, weekday, job = entry.groups()
        time(int(hour), int(minute))  # stops at an impossible time
        fits = [holds(date, day.day, 1, 31), holds(month, day.month, 1, 12), holds(weekday, day.isoweekday() % 7, 0, 6)]
        if job and all(fits):
            jobs.append(job)
    return jobs


def answer_lines(jobs, events, tries=False):
    """The answer lines for ``jobs``, in their order, with each one's number of ``START`` events if ``tries``."""
    statuses = replay(jobs, events)
    attention = [job for job in jobs if statuses[job] in FAIL]
    lines = [f"{job}: {statuses[job]}" for job in jobs]
    if tries:
        starts = [sum(e.job_id == job and e.event == "START" for e in events) for job in jobs]
        lines = [f"{line}, {count} {'try' if count == 1 else 'tries'}" for line, count in zip(lines, starts, strict=True)]
    return [*lines, f"Needs attention: {', '.join(attention) or 'none'}"]


def answer(case, jobs):
    """The answer lines for ``jobs``, in their order, from the case's scheduler.log."""
    return answer_lines(jobs, read(case))


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    # A block holds no other <answer>, so one that the text before the block mentions doesn't start it.
    found = re.findall(r"<answer>((?:(?!<answer>).)*?)</answer>", replies[-1], re.S) if replies else []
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
    return {"correct": True, "reason": f"the answer's {len(expected)} lines are right"}
