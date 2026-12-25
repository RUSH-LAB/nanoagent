"""Zoom, through the tools of Zoom's own MCP server.

The connector is the "Zoom MCP Server" 1.0.0 at mcp.zoom.us/mcp/zoom/streamable. Its tools/list needs a sign-in, so connector.json is
made of what Zoom publishes: the tools' names (developers.zoom.us/docs/mcp/zoom/); the arguments and answers of the REST operation
behind each (the OpenAPI files under developers.zoom.us/api/zoap/, version 2: meetings, my-notes, hub); and those of search, the
meeting search and the recordings as two repositories of Zoom's describe them, github.com/zoom/skills at 6b69d032 and
zoom/zoom-mcp-plugin-for-claude at 11530e3f. The page and files have no licence: every description is our own. Left out: ask, a model's
answer; in_meeting_control, since no meeting is live at midnight; the sharing of documents; search_describe_capabilities, for search
has no filters here; and two deprecated tools for files. Arguments left out are refused by name: instant meetings, scheduling
for someone else, registration, breakout rooms, templates, folders, XML, the trash.

What Zoom does follows those sources, read on 2026-12-25:

  * a start is local time with a time zone, by default the account's, or UTC with a Z; a new meeting without one, or with one in the
    past, starts now. A duration is 1 to 1,440 minutes, by default 60. A passcode is made up unless default_password is false;
  * type 8 repeats every 1 to 99 days, 50 weeks or 10 months, at most 60 times, until end_times or end_date_time. A change or delete
    without occurrence_id is for the whole series; one occurrence takes its start, duration, agenda and six settings. A series
    moves only with its recurrence. An occurrence's id is its first start in epoch milliseconds;
  * a waiting room turns join_before_host off, and meeting_invitees replaces the whole list;
  * a meeting number stands for its latest past meeting, a UUID for one meeting. Each occurrence is one search result;
  * search orders by relevance and nearness in time. recordings_list takes UTC dates, only today without from, and of a longer
    range lists the last month before to. A file has at most 100 KB.

Where they do not settle it, the choice made here is this:

  * a start in the past, a series moved without its recurrence and an unknown occurrence_id are refused in an update, where Zoom
    ignores them silently. So is a new series without a start or with one in the past, or all of it would be at midnight; and so are
    join_before_host with a waiting room, a local time the clocks skip, and a recurrence of more than 60;
  * a change of the whole series also replaces what an occurrence had of its own; a new recurrence starts all occurrences anew. A
    month without the day is skipped, and a series begins on its first day that fits. An occurrence that is over stays as it was;
  * topic is required. Two meetings may be at the same time. Update and delete answer with a line of text, where Zoom answers nothing;
  * a word is found by apps.py's rules, in the topic, agenda, people, summary, next steps, transcript or text; any word is enough.
    Of the meetings with one number the nearest comes first, its others after all else that has as many of the words. Without words
    search_meetings goes by time. The names of the fields that these sources do not name are our own;
  * get_meeting_assets shows the settings and invitees of a scheduled meeting, or no tool would. Links are made up from ids.
    Invitations are not sent, and no start_url is shown: it is the host's credential.

The data file: ``user``, whose account it is; and maybe the lists of SHAPES below, which names every field. Now is midnight at the
start of the run's date in the user's time zone. Times are UTC, as 2026-02-02T10:14:09Z.

  * ``meetings`` are those scheduled. One with no ``host`` is hosted by the user, others have the user among their invitees. Type 2 has
    a ``start_time``, not before now, and a ``duration``; 8 also a ``recurrence`` and its ``occurrences``, which a check compares with it
    and names when they differ; 3 has none of these;
  * ``past_meetings`` are those over, one for each time held; ``id`` is the meeting number. Only one that is ``recorded`` has a
    ``transcript``. ``files`` are the ids of its documents;
  * ``notes`` are the user's own, maybe of the past meeting ``meeting_uuid``; ``files`` are the documents.
"""

import calendar
import functools
import hashlib
import json
import re
import zlib
import zoneinfo
from base64 import urlsafe_b64decode, urlsafe_b64encode
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from urllib.parse import unquote

from apps import App, ToolError, hits, problem, terms

CREATE = next(tool for tool in json.loads(Path(__file__).with_name("connector.json").read_text())["tools"] if tool["name"] == "meeting_create")["inputSchema"]["properties"]
SCHEDULED, NO_FIXED_TIME, RECURRING = 2, 3, 8
MOST, BYTES = 60, 100 * 1024
DEFAULTS = {
    "host_video": False, "participant_video": False, "join_before_host": False, "jbh_time": 0, "mute_upon_entry": False, "waiting_room": False,
    "auto_recording": "none", "meeting_authentication": False, "alternative_hosts": "", "meeting_invitees": [],
}
OF_AN_OCCURRENCE = ("host_video", "participant_video", "join_before_host", "mute_upon_entry", "waiting_room", "auto_recording")
FORMATS = {"doc": "markdown", "paper_doc": "markdown", "presentation": "markdown", "spreadsheet": "csv"}

STRING, FILLED, FLAG = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}
EMAIL = CREATE["settings"]["properties"]["meeting_invitees"]["items"]["properties"]["email"]
TIME = STRING | {"pattern": "^(19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
OFFSET = STRING | {"pattern": r"^[0-9]{2}:[0-5][0-9]:[0-5][0-9]\.[0-9]{3}$"}
NUMBER = {"type": "integer", "minimum": 10**8, "maximum": 10**11 - 1}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row(needed, maybe)}


HOST = row({"name": FILLED, "email": EMAIL}, {})
TRANSCRIPT = rows({"start": OFFSET, "end": OFFSET, "speaker": FILLED, "text": STRING}, {})
CHANGES = {"agenda": CREATE["agenda"], "settings": CREATE["settings"]}
SHAPES = {
    "meetings": rows(
        {"id": NUMBER, "topic": CREATE["topic"], "type": CREATE["type"], "timezone": FILLED},
        {
            "start_time": TIME, "duration": CREATE["duration"], "password": CREATE["password"], "recurrence": CREATE["recurrence"], "host": HOST, "created_at": TIME, **CHANGES,
            "occurrences": rows({"occurrence_id": STRING, "start_time": TIME, "duration": CREATE["duration"], "status": STRING | {"enum": ["available", "deleted"]}}, CHANGES),
        },
    ),
    "past_meetings": rows(
        {"uuid": FILLED, "id": NUMBER, "topic": CREATE["topic"], "timezone": FILLED, "start_time": TIME, "end_time": TIME, "participants": rows({"name": FILLED}, {"email": EMAIL})},
        {"host": HOST, "agenda": CREATE["agenda"], "summary": FILLED, "next_steps": {"type": "array", "minItems": 1, "items": FILLED}, "recorded": FLAG, "transcript": TRANSCRIPT, "files": {"type": "array", "items": STRING}},
    ),
    "notes": rows({"id": FILLED, "name": FILLED, "created_time": TIME, "modified_time": TIME}, {"manual_note_content": STRING, "generated_note_content": STRING, "transcript": TRANSCRIPT, "meeting_uuid": STRING}),
    "files": rows({"id": FILLED, "name": STRING, "type": STRING | {"enum": list(FORMATS)}, "content": STRING, "create_time": TIME, "modify_time": TIME}, {}),
}
DATA = row({"user": row({"name": FILLED, "email": EMAIL, "timezone": FILLED}, {})}, SHAPES)


def fail(status: int, code: int, message: str) -> ToolError:
    """An error of the API, as the server passes it on."""
    return ToolError(f"Upstream API returned error status code: {status}, body: {json.dumps({'code': code, 'message': message}, ensure_ascii=False)}")


def bad(message: str) -> ToolError:
    return fail(400, 300, message)


@contextmanager
def checked() -> Iterator[None]:
    """What the functions below find wrong with what the agent gave is the tool's error."""
    try:
        yield
    except (ValueError, OverflowError) as error:
        raise bad(str(error)) from None


zones = functools.cache(zoneinfo.available_timezones)


def zone(name: str) -> zoneinfo.ZoneInfo:
    if name not in zones():
        raise ValueError(f"timezone: {name!r} is not an IANA time zone, such as America/New_York")
    return zoneinfo.ZoneInfo(name)


def stamp(at: datetime) -> str:
    return at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def epoch(at: datetime) -> int:
    return round(at.timestamp())


def instant(clock: datetime, place: str) -> datetime:
    """When the clocks of ``place`` show this, the first time if they do so twice."""
    at = clock.replace(tzinfo=zone(place)).astimezone(UTC)
    if at.astimezone(zone(place)).replace(tzinfo=None) != clock:
        raise ValueError(f"there is no {clock:%Y-%m-%dT%H:%M:%S} in {place}: the clocks skip it that day. Choose another time")
    return at


def read(name: str, text: str, place: str | None) -> datetime:
    """A time the agent gave: UTC with a Z, else by the clocks of ``place``."""
    if not re.fullmatch(r"(19|20)\d\d-\d\d-\d\dT\d\d:\d\d(:\d\d)?Z?", text, re.ASCII) or place is None and text[-1] != "Z":
        raise ValueError(f"{name} must be a time from 1900 to 2099, in UTC as 2026-03-31T20:00:00Z{'' if place is None else ' or in the time zone as 2026-03-31T15:00:00'}, not {text!r}")
    at = datetime.fromisoformat(text)
    at = at if at.tzinfo else instant(at, place)
    if not 1900 <= at.year <= 2099:
        raise ValueError(f"{name}: {text} is not from 1900 to 2099 in UTC")
    return at


def repeat(recurrence: dict) -> dict:
    """The recurrence with what it leaves out, when it is one."""
    kind = recurrence["type"]
    own = {1: (), 2: ("weekly_days",), 3: ("monthly_day", "monthly_week", "monthly_week_day")}[kind]
    if foreign := set(recurrence) - {"type", "repeat_interval", "end_times", "end_date_time", *own}:
        raise ValueError(f"recurrence: {', '.join(sorted(foreign))} is not for type {kind} (1 daily, 2 weekly, 3 monthly)")
    if "end_times" in recurrence and "end_date_time" in recurrence:
        raise ValueError("recurrence: end_times cannot be used with end_date_time")
    whole = {"repeat_interval": 1, **({} if "end_date_time" in recurrence else {"end_times": 1}), **recurrence}
    if whole["repeat_interval"] > (most := {1: 99, 2: 50, 3: 10}[kind]):
        raise ValueError(f"recurrence: repeat_interval is at most {most} for type {kind}")
    if kind == 2 and "weekly_days" not in whole:
        raise ValueError("recurrence: a weekly meeting needs weekly_days, such as 2,4 for Monday and Wednesday")
    if kind == 3:
        if ("monthly_week" in whole) != ("monthly_week_day" in whole) or "monthly_day" in whole and "monthly_week" in whole:
            raise ValueError("recurrence: a monthly meeting takes monthly_day, or monthly_week and monthly_week_day together")
        if "monthly_week" not in whole:
            whole.setdefault("monthly_day", 1)
    return whole


def days(first: date, rule: dict) -> Iterator[date]:
    """The days the rule names, from the beginning of the first day's week or month on, without end."""
    step = 0
    while True:
        if rule["type"] == 1:
            yield first + timedelta(step)
        elif rule["type"] == 2:
            sunday = first - timedelta(first.isoweekday() % 7)
            yield from (sunday + timedelta(7 * step + int(day) - 1) for day in sorted(set(rule["weekly_days"].split(","))))
        else:
            year, month = divmod(first.year * 12 + first.month - 1 + step, 12)
            last = calendar.monthrange(year, month + 1)[1]
            day = rule.get("monthly_day")
            if day is None:
                fitting = [day for day in range(1, last + 1) if date(year, month + 1, day).isoweekday() % 7 + 1 == rule["monthly_week_day"]]
                day = fitting[rule["monthly_week"] - (rule["monthly_week"] > 0)]
            if day <= last:
                yield date(year, month + 1, day)
        step += rule["repeat_interval"]


def expand(start: datetime, place: str, recurrence: dict) -> list[datetime]:
    """When a series that starts then takes place."""
    rule, clock, found = repeat(recurrence), start.astimezone(zone(place)).replace(tzinfo=None), []
    until = read("recurrence: end_date_time", rule["end_date_time"], None) if "end_date_time" in rule else None
    for day in days(clock.date(), rule):
        if day < clock.date():
            continue
        at = instant(datetime.combine(day, clock.time()), place)
        if until and at > until:
            break
        if len(found) == MOST or at.year > 2099:
            raise ValueError(f"recurrence: a meeting takes place at most {MOST} times, and before 2100. Choose an earlier end_date_time")
        found.append(at)
        if len(found) == rule.get("end_times"):
            break
    if not found:
        raise ValueError("recurrence: end_date_time is before the first time the meeting would take place")
    return found


def settled(given: dict, before: dict) -> dict:
    """The settings after a change."""
    after = before | given
    if after["waiting_room"] and given.get("join_before_host"):
        raise ValueError("settings: join_before_host cannot be on while waiting_room is on. Turn one of them off")
    if after["waiting_room"]:
        after["join_before_host"] = False
    if wrong := [host for host in after["alternative_hosts"].split(";") if host.strip() and problem(EMAIL, host.strip(), "", {})]:
        raise ValueError(f"settings: alternative_hosts must be email addresses separated by semicolons, not {', '.join(wrong)}")
    invited = [invitee["email"].casefold() for invitee in after["meeting_invitees"]]
    if len(set(invited)) != len(invited):
        raise ValueError("settings: meeting_invitees has the same email address twice")
    return after


def link(kind: str, key: str) -> str:
    return f"https://{'zoom.us/rec/share' if kind == 'recording' else f'docs.zoom.us/{kind}'}/{hashlib.sha256(key.encode()).hexdigest()[:32] if kind == 'recording' else key}"


def spoken(lines: list[dict]) -> dict:
    """A transcript as the API gives it."""
    speakers = {name: str(at) for at, name in enumerate(dict.fromkeys(line["speaker"] for line in lines), 1)}
    return {
        "items": [{"text": line["text"], "start_time": line["start"], "end_time": line["end"], "speaker_id": speakers[line["speaker"]]} for line in lines],
        "speakers": [{"speaker_id": number, "display_name": name} for name, number in speakers.items()],
    }


class Zoom(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.me = self.state["user"]
        self.now = datetime.combine(self.today, time(), zone(self.me["timezone"])).astimezone(UTC)
        self.meetings = self.by("meetings", "id")
        self.past, self.notes, self.files = self.by("past_meetings", "uuid"), self.by("notes", "id"), self.by("files", "id")
        for meeting in self.meetings.values():
            self.check_meeting(meeting)
        held = set()
        for past in self.past.values():
            start, end = self.over("past_meetings", past["start_time"]), self.over("past_meetings", past["end_time"])
            if start >= end or (past["id"], start) in held:
                raise ValueError(f"past_meetings: {past['uuid']}: it ends before it starts, or another one of its id starts at that time")
            held.add((past["id"], start))
            zone(past["timezone"])
            if not self.hosts(past) and self.me["email"].casefold() not in {person.get("email", "").casefold() for person in past["participants"]}:
                raise ValueError(f"past_meetings: {past['uuid']}: the user is neither its host nor one of its participants")
            if past["id"] in self.meetings and self.host(past) != self.host(self.meetings[past["id"]]):
                raise ValueError(f"past_meetings: {past['uuid']}: the scheduled meeting {past['id']} has another host")
            emails = [person["email"].casefold() for person in past["participants"] if "email" in person]
            if len(set(emails)) != len(emails):
                raise ValueError(f"past_meetings: {past['uuid']}: two participants have the same email address")
            hours, minutes, seconds = max((line["end"] for line in past.get("transcript", [])), default="0:0:0").split(":")
            if timedelta(hours=int(hours), minutes=int(minutes), seconds=float(seconds)) > end - start:
                raise ValueError(f"past_meetings: {past['uuid']}: its transcript is longer than the meeting")
            if "transcript" in past and not past.get("recorded"):
                raise ValueError(f"past_meetings: {past['uuid']}: only a recorded meeting has a transcript; without a recording it belongs in a note")
            if unknown := set(past.get("files", [])) - set(self.files):
                raise ValueError(f"past_meetings: {past['uuid']}: files: not in files: {sorted(unknown)}")
        for name, made, changed in (("notes", "created_time", "modified_time"), ("files", "create_time", "modify_time")):
            if wrong := [item["id"] for item in self.state.get(name, []) if self.over(name, item[made]) > self.over(name, item[changed])]:
                raise ValueError(f"{name}: changed before they were made: {wrong}")
        for item in [*self.past.values(), *self.notes.values()]:
            lines = item.get("transcript", [])
            if any(line["start"] > line["end"] for line in lines) or [line["start"] for line in lines] != sorted(line["start"] for line in lines):
                raise ValueError(f"the transcript of {item.get('uuid', item.get('id'))} is not in the order of time")
        if unknown := {note["meeting_uuid"] for note in self.notes.values() if "meeting_uuid" in note} - set(self.past):
            raise ValueError(f"notes: meeting_uuid: not in past_meetings: {sorted(unknown)}")
        if large := [file["id"] for file in self.files.values() if len(file["content"].encode()) > BYTES]:
            raise ValueError(f"files: more than 100 KB: {large}")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """Without the optional arguments an agent filled in with nothing. An empty occurrence_id stays, to be refused: it must not
        turn into the whole series. In an update an empty agenda clears the one there is, and an empty password is refused. A
        meeting number may be a number or a text, with spaces or hyphens."""
        stays = {"occurrence_id": ("", None), **({"agenda": ("",), "password": ("",)} if tool["name"] == "meeting_update" else {})}
        given = {key: value for key, value in arguments.items() if value not in ("", None, {}, []) or value in stays.get(key, ())}
        for key in {"meetingId", "meeting_id"} & set(given):
            wanted, value = tool["inputSchema"]["properties"].get(key, {}).get("type"), given[key]
            if wanted == "string" and type(value) is int:
                given[key] = str(value)
            elif wanted == "integer" and isinstance(value, str) and re.fullmatch(r"\d[\d -]{7,14}", value, re.ASCII):
                given[key] = int(re.sub("[ -]", "", value))
        return given

    def by(self, name: str, key: str) -> dict:
        found = {item[key]: item for item in self.state.get(name, [])}
        if len(found) != len(self.state.get(name, [])):
            raise ValueError(f"{name}: two have the same {key}")
        return found

    def over(self, name: str, text: str) -> datetime:
        if (at := datetime.fromisoformat(text)) > self.now:
            raise ValueError(f"{name}: {text} is after the start of the run's date, {stamp(self.now)}")
        return at

    def check_meeting(self, meeting: dict) -> None:
        name, kind = f"meetings: {meeting['id']}", meeting["type"]
        needed = {SCHEDULED: {"start_time", "duration"}, NO_FIXED_TIME: set(), RECURRING: {"start_time", "duration", "recurrence", "occurrences"}}[kind]
        if set(meeting) & {"start_time", "duration", "recurrence", "occurrences"} != needed:
            raise ValueError(f"{name}: of start_time, duration, recurrence and occurrences, type {kind} has {', '.join(sorted(needed)) or 'none'}")
        zone(meeting["timezone"])
        if "created_at" in meeting:
            self.over(name, meeting["created_at"])
        for given in [meeting, *meeting.get("occurrences", [])]:
            settings = given.get("settings", {})
            if settled(settings, DEFAULTS) != DEFAULTS | settings or given is not meeting and not set(settings) <= set(OF_AN_OCCURRENCE):
                raise ValueError(f"{name}: settings: one occurrence has only {', '.join(OF_AN_OCCURRENCE)}")
        people = {invitee["email"].casefold() for invitee in self.settings(meeting)["meeting_invitees"]} | {host.strip().casefold() for host in self.settings(meeting)["alternative_hosts"].split(";")}
        if not self.hosts(meeting) and self.me["email"].casefold() not in people:
            raise ValueError(f"{name}: the user is neither its host nor invited")
        if kind == SCHEDULED and datetime.fromisoformat(meeting["start_time"]) < self.now:
            raise ValueError(f"{name}: starts before the run's date, {stamp(self.now)}: one that took place belongs in past_meetings")
        if kind == RECURRING:
            times = expand(datetime.fromisoformat(meeting["start_time"]), meeting["timezone"], meeting["recurrence"])
            ids = [str(epoch(at) * 1000) for at in times]
            if [occurrence["occurrence_id"] for occurrence in meeting["occurrences"]] != ids or stamp(times[0]) != meeting["start_time"]:
                raise ValueError(f"{name}: by its recurrence it starts at {stamp(times[0])} and its occurrences are {dict(zip(ids, map(stamp, times)))}")
            for occurrence in meeting["occurrences"]:
                datetime.fromisoformat(occurrence["start_time"])

    def host(self, meeting: dict) -> dict:
        return meeting.get("host") or {"name": self.me["name"], "email": self.me["email"]}

    def hosts(self, meeting: dict) -> bool:
        return self.host(meeting)["email"].casefold() == self.me["email"].casefold()

    def settings(self, meeting: dict) -> dict:
        return DEFAULTS | meeting.get("settings", {})

    # What the tools show.

    def join_url(self, meeting: dict) -> str:
        secret = f"?pwd={hashlib.sha256(f'{meeting["id"]} {meeting["password"]}'.encode()).hexdigest()[:24]}" if "password" in meeting else ""
        return f"https://zoom.us/j/{meeting['id']}{secret}"

    def show_scheduled(self, meeting: dict) -> dict:
        shown = {"id": meeting["id"], "host_email": self.host(meeting)["email"], "topic": meeting["topic"], "type": meeting["type"], "status": "waiting"}
        shown |= {key: meeting[key] for key in ("start_time", "duration", "timezone", "agenda", "created_at", "password") if key in meeting} | {"join_url": self.join_url(meeting)}
        shown |= {key: meeting[key] for key in ("recurrence", "occurrences") if key in meeting}
        return shown | ({"settings": self.settings(meeting)} if self.hosts(meeting) else {"meeting_invitees": self.settings(meeting)["meeting_invitees"]})

    def base(self, meeting: dict, attendees: list[dict]) -> dict:
        host = self.host(meeting)
        others = [person for person in attendees if person.get("email", "").casefold() != host["email"].casefold()]
        return {"topic": meeting["topic"], "meeting_number": meeting["id"], "timezone": meeting["timezone"], "host": host, "is_host": self.hosts(meeting), "attendees": [host, *others]}

    def show_past(self, past: dict) -> dict:
        return self.base(past, past["participants"]) | {
            "meeting_uuid": past["uuid"], "status": "ended", "meeting_start_time": past["start_time"], "meeting_end_time": past["end_time"], **({"agenda": past["agenda"]} if "agenda" in past else {}),
            "has_summary": "summary" in past or "next_steps" in past, "has_recording": past.get("recorded", False), "has_transcript": "transcript" in past,
        }

    def upcoming(self, meeting: dict) -> Iterator[tuple[datetime | None, str, dict]]:
        """What is still to come of a scheduled meeting: when, which occurrence, and how a search shows it."""
        for one in meeting.get("occurrences", [meeting]):
            start = datetime.fromisoformat(one["start_time"]) if "start_time" in one else None
            if one.get("status") == "deleted" or start and start < self.now:
                continue
            shown = self.base(meeting, self.settings(meeting)["meeting_invitees"]) | {"status": "scheduled", "recurring": meeting["type"] != SCHEDULED}
            shown |= {"occurrence_id": one["occurrence_id"]} if "occurrence_id" in one else {}
            if start:
                shown |= {"schedule_start_time": one["start_time"], "schedule_end_time": stamp(start + timedelta(minutes=one["duration"]))}
            agenda = one.get("agenda", meeting.get("agenda"))
            yield start, one.get("occurrence_id", ""), shown | ({"agenda": agenda} if agenda else {}) | {"join_url": self.join_url(meeting)}

    def every_meeting(self) -> Iterator[tuple[datetime | None, str, list[str], dict]]:
        """Every meeting past and to come: its start, a key of its own, the texts a search reads, and how it is shown."""
        for past in self.past.values():
            shown = self.show_past(past)
            texts = [past.get("summary", ""), *past.get("next_steps", []), *(line["text"] for line in past.get("transcript", []))]
            yield datetime.fromisoformat(past["start_time"]), past["uuid"], [*self.texts(shown), *texts], shown
        for meeting in self.meetings.values():
            for start, occurrence, shown in self.upcoming(meeting):
                yield start, f"{meeting['id']} {occurrence}", self.texts(shown), shown

    def texts(self, shown: dict) -> list[str]:
        return [shown["topic"], shown.get("agenda", ""), str(shown["meeting_number"]), *(person.get(key, "") for person in shown["attendees"] for key in ("name", "email"))]

    def query(self, text: str) -> str:
        """What is searched for, with a known meeting number written as Zoom shows it, 829 1123 4567, in one."""
        known = {str(meeting["id"]) for meeting in [*self.meetings.values(), *self.past.values()]}
        return re.sub(r"(?<!\d)\d{3} \d{3,4} \d{3,4}(?!\d)", lambda found: joined if (joined := found[0].replace(" ", "")) in known else found[0], text, flags=re.ASCII)

    def nearness(self, at: datetime | None) -> int:
        return 10**12 if at is None else abs(epoch(at) - epoch(self.now))

    def ranked(self, found: list[tuple[int, datetime | None, str, dict]]) -> list[tuple[list, dict]]:
        """The items of a page: those with most of the words first, then the nearest in time, and of one meeting number the nearest
        before all other meetings' further ones."""
        items, seen = [], set()
        for score, at, key, shown in sorted(found, key=lambda one: (-one[0], self.nearness(one[1]), one[2])):
            series = (score, shown.get("meeting_number", key))
            items.append(([-score, series in seen, self.nearness(at), key], shown))
            seen.add(series)
        return items

    def page(self, items: list[tuple[list, dict]], size: int, token: str | None, *query) -> tuple[list[dict], str]:
        """The page after the token's item, each item an order and what is shown, and the token of the next page."""
        items = sorted(items, key=lambda item: item[0])

        def seal(order: list) -> str:
            return hashlib.sha256(json.dumps([query, order]).encode()).hexdigest()[:16]

        if token is not None:
            try:
                last, sealed = json.loads(urlsafe_b64decode(token))
            except (ValueError, TypeError, RecursionError):
                last, sealed = None, None
            if last is None or sealed != seal(last):
                raise bad("The next page token is invalid or expired. Send it as it was given, with the same other arguments")
            items = [item for item in items if item[0] > last]
        more = urlsafe_b64encode(json.dumps([items[size - 1][0], seal(items[size - 1][0])]).encode()).decode() if len(items) > size else ""
        return [shown for _, shown in items[:size]], more

    def latest(self, meeting_id: str, recorded: bool = False) -> dict | None:
        """The past meeting of this UUID, or the latest of this number."""
        for uuid in (meeting_id, unquote(meeting_id), unquote(unquote(meeting_id))):
            if uuid in self.past:
                return self.past[uuid]
        number = re.sub(r"[\s-]", "", meeting_id)
        return max((past for past in self.past.values() if str(past["id"]) == number and (past.get("recorded") or not recorded)), key=lambda past: past["start_time"], default=None)

    # Finding and reading.

    def search_meetings(self, page_size: int, q: str = "", next_page_token: str | None = None, **window) -> dict:
        with checked():
            start, end = (self.bound(name, window[name]) if name in window else None for name in ("from", "to"))
            if start and end and start > end:
                raise ValueError("from is after to")
        q = self.query(q)
        matching, asked = [], terms(q)
        for at, key, texts, shown in self.every_meeting():
            score = hits(q, *texts) if asked else 0
            if (score or not asked) and (at or not window) and not (start and at < start) and not (end and at > end):
                matching.append((score, at, key, shown))
        items = self.ranked(matching) if asked else [([10**12 if at is None else epoch(at), key], shown) for _, at, key, shown in matching]
        found, more = self.page(items, page_size, next_page_token, "search_meetings", q, window)
        return {"meetings": found, "total_records": len(items), "page_size": page_size, "next_page_token": more}

    def bound(self, name: str, text: str) -> datetime:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", text, re.ASCII):
            text += "T00:00:00Z" if name == "from" else "T23:59:59Z"
        return read(name, text if text.endswith("Z") else f"{text}Z", None)

    def search(self, page_size: int, query: str = "", datasource_filters: list | None = None, next_page_token: str | None = None) -> dict:
        sources = sorted({chosen["datasource"] for chosen in datasource_filters}) if datasource_filters else ["zoom_canvas", "zoom_meeting", "zoom_my_notes"]
        every = []
        if "zoom_meeting" in sources:
            every += [("zoom_meeting", *meeting) for meeting in self.every_meeting()]
        if "zoom_my_notes" in sources:
            for note in self.notes.values():
                said = [line["text"] for line in note.get("transcript", [])]
                texts = [note["name"], note.get("manual_note_content", ""), note.get("generated_note_content", ""), *said]
                every.append(("zoom_my_notes", datetime.fromisoformat(note["modified_time"]), note["id"], texts, self.show_note(note) | {"has_transcript": bool(said)}))
        if "zoom_canvas" in sources:
            every += [("zoom_canvas", datetime.fromisoformat(file["modify_time"]), file["id"], [file["name"], file["content"]], self.show_file(file)) for file in self.files.values()]
        query = self.query(query)
        matching, asked = [], terms(query)
        for source, at, key, texts, shown in every:
            if (score := hits(query, *texts) if asked else 0) or not asked:
                matching.append((score, at, f"{source} {key}", {"datasource": source, **shown}))
        items = self.ranked(matching)
        found, more = self.page(items, page_size, next_page_token, "search", query, sources)
        return {"data": found, "has_more": bool(more), "next_page_token": more}

    def show_note(self, note: dict) -> dict:
        shown = {"note_id": note["id"], "note_name": note["name"], "note_link": link("doc", note["id"]), "created_time": note["created_time"], "modified_time": note["modified_time"]}
        return shown | ({"meeting_uuid": note["meeting_uuid"]} if "meeting_uuid" in note else {})

    def show_file(self, file: dict) -> dict:
        return {"file_id": file["id"], "title": file["name"], "file_type": file["type"], "file_link": link(file["type"], file["id"]), "create_time": file["create_time"], "modify_time": file["modify_time"]}

    def get_meeting_assets(self, meetingId: str) -> dict:
        past, number = self.latest(meetingId), re.sub(r"[\s-]", "", meetingId)
        scheduled = next((meeting for meeting in self.meetings.values() if str(meeting["id"]) == number), None)
        if past is None and scheduled is None:
            raise fail(404, 3001, f"Meeting does not exist: {meetingId}. search_meetings gives the numbers and UUIDs of meetings")
        shown = {}
        if past:
            shown = self.show_past(past) | {key: past[key] for key in ("summary", "next_steps") if key in past}
            shown |= {"recording": {"share_url": link("recording", past["uuid"])}} if past.get("recorded") else {}
            shown |= {"my_notes": [self.show_note(note) for note in self.notes.values() if note.get("meeting_uuid") == past["uuid"]], "files": [self.show_file(self.files[file]) for file in past.get("files", [])]}
        return shown | ({"scheduled": self.show_scheduled(scheduled)} if scheduled else {})

    def recordings_list(self, page_size: int, meeting_id: int | None = None, next_page_token: str | None = None, **window) -> dict:
        given = {}
        for name, text in window.items():
            try:
                if not re.fullmatch(r"(19|20)\d\d-\d\d-\d\d", text, re.ASCII):
                    raise ValueError
                given[name] = date.fromisoformat(text)
            except ValueError:
                raise bad(f"{name} must be a UTC date from 1900 to 2099, as 2026-02-01, not {text!r}") from None
        today = self.now.date()
        end = given.get("to", max(today, given.get("from", today)))
        year, month = divmod(end.year * 12 + end.month - 2, 12)
        earliest = date(year, month + 1, min(end.day, calendar.monthrange(year, month + 1)[1]))
        start = max(given.get("from", earliest if "to" in given else today), earliest)
        if start > end:
            raise bad("from is after to")
        items = []
        for past in self.past.values():
            at = datetime.fromisoformat(past["start_time"])
            if past.get("recorded") and self.hosts(past) and start <= at.date() <= end and meeting_id in (None, past["id"]):
                minutes = -(-(epoch(datetime.fromisoformat(past["end_time"])) - epoch(at)) // 60)
                shown = {"uuid": past["uuid"], "id": past["id"], "topic": past["topic"], "start_time": past["start_time"], "timezone": past["timezone"], "duration": minutes, "share_url": link("recording", past["uuid"])}
                items.append(([-epoch(at), past["uuid"]], shown))
        found, more = self.page(items, page_size, next_page_token, "recordings_list", window, meeting_id)
        return {"from": str(start), "to": str(end), "page_size": page_size, "total_records": len(items), "next_page_token": more, "meetings": found}

    def get_recording_resource(self, meetingId: str, types: str = "transcript,summary,nextStep,playUrl") -> dict:
        past = self.latest(meetingId, recorded=True)
        if past is None or not past.get("recorded"):
            raise fail(404, 3301, f"There is no recording for this session: {meetingId}. search_meetings tells which meetings have one, and get_meeting_assets gives a summary without one")
        every = {"transcript": spoken(past["transcript"]) if "transcript" in past else None, "summary": past.get("summary"), "nextStep": past.get("next_steps"), "playUrl": link("recording", past["uuid"])}
        return {"meeting_uuid": past["uuid"], "meeting_number": past["id"], "topic": past["topic"], "start_time": past["start_time"]} | {kind: every[kind] for kind in every if kind in re.split(", ?", types)}

    def my_notes_get_note_content(self, noteId: str, include: str | None = None) -> dict:
        if (note := self.notes.get(noteId)) is None:
            raise fail(404, 404, f"The requested resource was not found: {noteId}. search with the datasource zoom_my_notes gives the ids of notes")
        shown = {"note_id": note["id"], "note_name": note["name"], "note_url": link("doc", note["id"]), "manual_note_content": note.get("manual_note_content", "")}
        shown |= {"generated_note_content": note["generated_note_content"]} if "generated_note_content" in note else {}
        return shown | ({"transcript": spoken(note["transcript"])} if include and "transcript" in note else {})

    def hub_get_file_content(self, fileId: str, format: str) -> dict:
        if (file := self.files.get(fileId)) is None:
            raise fail(404, 404, f"File Not Found/Deleted: {fileId}. search with the datasource zoom_canvas gives the ids of files")
        if format != FORMATS[file["type"]]:
            raise fail(400, 5151, f"Type and file type mismatch: a {file['type']} is read as {FORMATS[file['type']]}")
        return {"file_name": file["name"], "file_content": file["content"]}

    def hub_create_file_from_content(self, file_type: str, file_name: str = "", content: str = "") -> dict:
        if len(content.encode()) > BYTES:
            raise fail(400, 5109, "The size of content exceeds the limit: 100 KB")
        while (key := hashlib.sha256(f"file {self.new_number()}".encode()).hexdigest()[:22]) in self.files:
            pass
        self.state.setdefault("files", []).append({"id": key, "name": file_name, "type": file_type, "content": content, "create_time": stamp(self.now), "modify_time": stamp(self.now)})
        return {"file_id": key, "file_link": link(file_type, key)}

    # Scheduling.

    def plan(self, kind: int, place: str, start: datetime, duration: int, recurrence: dict | None) -> dict:
        """What a meeting with a fixed time has of it."""
        if kind == SCHEDULED:
            return {"start_time": stamp(start), "duration": duration}
        times = expand(start, place, recurrence)
        occurrences = [{"occurrence_id": str(epoch(at) * 1000), "start_time": stamp(at), "duration": duration, "status": "available"} for at in times]
        return {"start_time": stamp(times[0]), "duration": duration, "recurrence": repeat(recurrence), "occurrences": occurrences}

    def meeting_create(self, topic: str, userId: str, default_password: bool, type: int = SCHEDULED, start_time: str | None = None, timezone: str | None = None,
                       duration: int | None = None, agenda: str | None = None, password: str | None = None, recurrence: dict | None = None, settings: dict | None = None) -> dict:
        if userId.casefold() not in ("me", self.me["email"].casefold()):
            raise fail(400, 3000, f"You cannot schedule a meeting for {userId}: userId must be me")
        self.fits(type, start_time, duration, recurrence)
        if type == RECURRING and recurrence is None:
            raise bad("A meeting of type 8 needs its recurrence, such as type 2 with weekly_days 2 and end_times 10")
        while (number := 81_000_000_000 + self.new_number() * 7_368_787 % 8_999_999_999) in {past["id"] for past in self.past.values()} | set(self.meetings):
            pass
        meeting = {"id": number, "topic": topic, "type": type, "timezone": timezone or self.me["timezone"], "created_at": stamp(self.now)}
        with checked():
            zone(meeting["timezone"])
            if type != NO_FIXED_TIME:
                start = read("start_time", start_time, meeting["timezone"]) if start_time is not None else self.now
                if type == RECURRING and (start_time is None or start < self.now):
                    raise ValueError(f"start_time: a series needs a start in the future, for all its meetings take place at that time of day. Now is {stamp(self.now)}")
                meeting |= self.plan(type, meeting["timezone"], max(start, self.now), duration or 60, recurrence)
            meeting["settings"] = settled(settings or {}, DEFAULTS)
        if password or default_password:
            meeting["password"] = password or f"{zlib.crc32(str(number).encode()) % 10**6:06}"
        meeting |= {"agenda": agenda} if agenda else {}
        self.state.setdefault("meetings", []).append(meeting)
        return self.show_scheduled(meeting)

    def fits(self, kind: int, start_time: str | None, duration: int | None, recurrence: dict | None) -> None:
        if kind == NO_FIXED_TIME and (start_time, duration, recurrence) != (None, None, None):
            raise bad("A meeting of type 3 has no fixed time: start_time, duration and recurrence are only for type 2 and 8")
        if kind != RECURRING and recurrence is not None:
            raise bad("recurrence is only for type 8, a recurring meeting with a fixed time. Send type 8 with it")

    def mine(self, number: int) -> dict:
        if (meeting := self.meetings.get(number)) is None:
            raise fail(404, 3001, f"Meeting does not exist: {number}. search_meetings gives the numbers of the scheduled meetings")
        if not self.hosts(meeting):
            raise fail(400, 3000, f"Only the host can do this, and the host of meeting {number} is {self.host(meeting)['email']}")
        return meeting

    def occurrence(self, meeting: dict, occurrence_id: str) -> dict:
        still = [one for one in meeting.get("occurrences", []) if one["status"] == "available" and datetime.fromisoformat(one["start_time"]) >= self.now]
        if found := next((one for one in still if one["occurrence_id"] == occurrence_id), None):
            return found
        raise bad(f"Invalid parameter: occurrence_id. Meeting {meeting['id']} {'has ' + ', '.join(f'{one["occurrence_id"]} at {one["start_time"]}' for one in still) + ' still to come' if still else 'has no occurrence to come'}")

    def meeting_update(self, meetingId: int, occurrence_id: str | None = None, **changes) -> str:
        meeting = self.mine(meetingId)
        if not changes:
            raise bad("Nothing to change: send at least one field of the meeting")
        lost = []
        with checked():
            if occurrence_id is not None:
                self.change_occurrence(meeting, self.occurrence(meeting, occurrence_id), changes)
                return f"Occurrence {occurrence_id} of meeting {meetingId} updated."
            lost = self.move(meeting, changes)
            if "settings" in changes:
                meeting["settings"] = settled(changes["settings"], self.settings(meeting))
        meeting |= {key: changes[key] for key in ("topic", "agenda", "password") if key in changes}
        for one in meeting.get("occurrences", []):
            if one["status"] == "deleted" or datetime.fromisoformat(one["start_time"]) < self.now:
                continue
            if "duration" in changes:
                one["duration"] = changes["duration"]
            if "agenda" in changes:
                one.pop("agenda", None)
            if "settings" in one and not (own := {key: value for key, value in one["settings"].items() if key not in changes.get("settings", {})}):
                del one["settings"]
            elif "settings" in one:
                one["settings"] = own
        return f"Meeting {meetingId} updated." + (f" Its occurrences were made anew, so these single changes no longer hold: {', '.join(lost)}." if lost else "")

    def future(self, text: str, place: str) -> datetime:
        if (at := read("start_time", text, place)) < self.now:
            raise ValueError(f"start_time must be in the future: {stamp(at)} is before now, {stamp(self.now)}. Send a later start_time")
        return at

    def move(self, meeting: dict, changes: dict) -> list[str]:
        """What changes of the meeting's type, time and recurrence. Gives the changes that single occurrences to come lose by it."""
        kind, recurrence = changes.get("type", meeting["type"]), changes.get("recurrence")
        self.fits(kind, changes.get("start_time"), changes.get("duration"), recurrence)
        if kind == meeting["type"] and not {"start_time", "timezone", "recurrence"} & set(changes):
            meeting |= {"duration": changes["duration"]} if "duration" in changes else {}
            return []
        place = changes.get("timezone", meeting["timezone"])
        zone(place)
        if kind != NO_FIXED_TIME:
            if "start_time" not in changes and ("timezone" in changes or "start_time" not in meeting):
                raise ValueError("start_time is needed too: when the meeting starts in that time zone")
            if kind == RECURRING and recurrence is None:
                raise ValueError("To move a whole series, or to make a meeting recurring, send its full recurrence too. To move one occurrence, send its occurrence_id")
            start = self.future(changes.get("start_time", meeting.get("start_time")), place)
            plan = self.plan(kind, place, start, changes.get("duration", meeting.get("duration", 60)), recurrence)
        lost = []
        for one in meeting.get("occurrences", []):
            planned, start = stamp(datetime.fromtimestamp(int(one["occurrence_id"]) / 1000, UTC)), one["start_time"]
            changed = one["duration"] != meeting["duration"] or bool({"agenda", "settings"} & set(one))
            if max(planned, start) >= stamp(self.now) and (one["status"] == "deleted" or start != planned or changed):
                lost.append(f"{planned} {'was cancelled' if one['status'] == 'deleted' else f'was moved to {start}' if start != planned else 'was changed'}")
        for key in ("start_time", "duration", "recurrence", "occurrences"):
            meeting.pop(key, None)
        meeting |= {"type": kind, "timezone": place} | (plan if kind != NO_FIXED_TIME else {})
        return lost

    def change_occurrence(self, meeting: dict, one: dict, changes: dict) -> None:
        settings = changes.get("settings", {})
        if foreign := [*(set(changes) - {"start_time", "timezone", "duration", "agenda", "settings"}), *(f"settings.{key}" for key in settings if key not in OF_AN_OCCURRENCE)]:
            raise ValueError(f"One occurrence cannot change {', '.join(sorted(foreign))}: leave occurrence_id out to change the whole series")
        if "timezone" in changes and "start_time" not in changes:
            raise ValueError("timezone is only for start_time: send both")
        if "start_time" in changes:
            one["start_time"] = stamp(self.future(changes["start_time"], changes.get("timezone", meeting["timezone"])))
        one |= {key: changes[key] for key in ("duration", "agenda") if key in changes}
        if settings:
            whole = self.settings(meeting) | one.get("settings", {})
            after = settled(settings, whole)
            one["settings"] = one.get("settings", {}) | {key: after[key] for key in OF_AN_OCCURRENCE if key in settings or after[key] != whole[key]}

    def meeting_delete(self, meetingId: int, occurrence_id: str | None = None) -> str:
        meeting = self.mine(meetingId)
        if occurrence_id is not None:
            self.occurrence(meeting, occurrence_id)["status"] = "deleted"
            return f"Occurrence {occurrence_id} of meeting {meetingId} deleted."
        self.state["meetings"].remove(meeting)
        return f"Meeting {meetingId} deleted."
