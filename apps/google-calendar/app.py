"""Google Calendar, through Google's own connector, https://calendarmcp.googleapis.com/mcp/v1.

connector.json is what that server answered to initialize and tools/list on 2026-12-24, copied whole (Google names no
version but "ESF" and no licence; its reference pages are CC BY 4.0). The tools are described under
https://developers.google.com/workspace/calendar/api/v3/reference/mcp, and what they leave out follows the API's pages
under https://developers.google.com/workspace/calendar/api/:

  * v3/reference/events, v3/reference/events/list: an event's fields; the window a list takes; cancelled events are not
    listed, but get gives them;
  * concepts/events-calendars, guides/recurringevents: timed and all-day events, time zones, repeats and exceptions;
  * concepts/sharing: what each access role sees; a shared calendar is not in the calendar list by itself;
  * concepts/inviting-attendees-to-events: an invitation puts a copy on the guest's calendar; the organizer's changes
    reach every copy, a guest's only their own, but for their answer;
  * guides/event-types, guides/calendar-status: what each type of event must be;
  * guides/errors: the errors, in its words where it has them.

What Google does not document, and is this app's choice, is marked "Undocumented". Sending mail and asking the person's
approval of a change are left out. A repeat rule may have FREQ (MONTHLY and YEARLY only on the first one's date),
INTERVAL, COUNT, UNTIL, WKST and, daily or weekly, BYDAY without a number, or be LEAP; any other is refused by name.

The data file: ``user``, the account's email, and ``calendars``, each {id (an email), summary, timeZone, accessRole (the
user's: ROLES), listed (whether list_calendars has it), events}, maybe with description and defaultReminders. The user's
primary calendar, always listed, is the one whose id is ``user``; one they cannot open has accessRole none. Emails are in lower case. An
event has id, summary, start, end, created and updated, and maybe others of FIELDS, as the tools return them, but:

  * a timed start or end is {dateTime, timeZone}, its dateTime YYYY-MM-DDTHH:MM:SS by that zone's clock, with an offset
    only the second time a clock shows an hour;
  * it is given once, on its organizer's calendar: a guest whose calendar is in the data has it there too. ``copies``
    {guest's email: fields of COPIED} is what is different on a guest's, such as {"colorId": "3"}. Only an
    invitation from someone with no calendar in the data is given on the guest's, with its ``organizer``;
  * a changed occurrence of a repeating event is an event of its own on the same calendar, with recurringEventId and
    originalStartTime and no id; a cancelled one needs only those two, created, updated and the status cancelled.
"""

import copy
import functools
import hashlib
import json
import re
import zoneinfo
from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

from apps import App, ToolError, problem

ROLES = ("none", "freeBusyReader", "reader", "writerWithoutPrivateAccess", "writer", "owner")
RESPONSES = ("needsAction", "declined", "tentative", "accepted")
FREE, BUSY = "AVAILABILITY_FREE", "AVAILABILITY_BUSY"
TYPES = ("DEFAULT", "OUT_OF_OFFICE", "FOCUS_TIME", "WORKING_LOCATION", "BIRTHDAY", "FROM_GMAIL")
# The types list_events returns when none is asked for.
LISTED = ("DEFAULT", "OUT_OF_OFFICE", "FOCUS_TIME", "FROM_GMAIL")
# What may be changed of an event of these types, of what a tool can change.
CHANGEABLE = {
    "BIRTHDAY": {"colorId", "summary", "overrideReminders", "useDefaultReminders", "start", "end"},
    "FROM_GMAIL": {"colorId", "overrideReminders", "useDefaultReminders", "visibility", "availability", "attendees"},
}
# An event's fields, in the order the connector lists them. Undocumented: whether the deprecated ones (transparency,
# conferenceUrl) are still filled, and what htmlLink looks like; the app leaves them out.
FIELDS = (
    "id", "status", "created", "updated", "summary", "description", "location", "creator", "organizer", "start", "end", "recurrence", "recurringEventId",
    "originalStartTime", "visibility", "attendees", "conferenceData", "colorId", "overrideReminders", "attachments", "guestPermissions", "eventType",
    "workingLocationProperties", "outOfOfficeProperties", "focusTimeProperties", "availability", "label", "taskId", "useDefaultReminders",
)
# What is seen of an event whose details are hidden.
BARE = ("id", "status", "start", "end", "recurrence", "recurringEventId", "originalStartTime", "visibility", "eventType", "availability")
# What each copy of an event has of its own (concepts/inviting-attendees-to-events, "Private event properties").
PRIVATE = {"availability", "colorId", "overrideReminders", "useDefaultReminders"}
# What a guest's copy may have otherwise than the organizer's event.
COPIED = (*sorted(PRIVATE), "status", "summary", "description", "location", "visibility", "start", "end", "conferenceData", "attachments")
# From the least strict.
VISIBILITIES = ("public", "default", "private")
# The rule Google asks of a birthday on 29 February.
LEAP = "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=-1"
# Words that alone find nothing.
COMMON = frozenset("a about all am an and any are as at be by do for from have i in is it me my of on or our that the this to we what when with you your".split())
ADDRESS = re.compile(r"(?<![^\s<>(),;:])[^\s<>(),;:@]+@[\w.-]*\w")
DAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")
DAY = timedelta(days=1)
# The years a time may be in, from and before. Undocumented: Calendar's own.
YEARS = (1900, 2200)
EMPTY = "The specified time range is empty."


def strict(schema):
    """A JSON Schema whose objects take no key it does not name, at any depth, which Google's leave open."""
    if isinstance(schema, list):
        return [strict(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    return {key: strict(value) for key, value in schema.items()} | ({"additionalProperties": False} if "properties" in schema else {})


SCHEMAS = {known["name"]: strict(known) for known in json.loads(Path(__file__).with_name("connector.json").read_text(encoding="utf-8"))["tools"]}


def data_schema() -> dict:
    """The data file's JSON Schema: an event is what get_event returns, and may have copies."""
    event = copy.deepcopy(SCHEMAS["get_event"]["outputSchema"])
    defs = {**event.pop("$defs"), "Event": event}
    copied = {"type": "object", "properties": {key: event["properties"][key] for key in COPIED}}
    event["properties"] = {key: event["properties"][key] for key in FIELDS} | {"copies": {"type": "object", "additionalProperties": copied}}
    for name, shown in {"Attendee": ("self", "organizer"), "Principal": ("self",)}.items():  # What shown() works out.
        for key in shown:
            del defs[name]["properties"][key]
    for name, required in {"Attendee": ["email"], "Principal": ["email"], "Attachment": ["fileUrl"], "Reminder": ["method", "minutes"]}.items():
        defs[name]["required"] = required
    text = {"type": "string"}
    calendar = {
        "id": text, "summary": text, "timeZone": text, "accessRole": {"enum": list(ROLES)}, "listed": {"type": "boolean"},
        "events": {"type": "array", "items": {"$ref": "#/$defs/Event"}},
        "description": text, "defaultReminders": {"type": "array", "items": {"$ref": "#/$defs/Reminder"}},
    }
    calendars = {"type": "array", "items": {"type": "object", "properties": calendar, "required": list(calendar)[:6]}}
    return strict({"type": "object", "properties": {"user": text, "calendars": calendars}, "required": ["user", "calendars"], "$defs": defs})


def tool(function):
    """A tool, refusing the unknown keys inside its arguments, which apps.py lets pass."""

    @functools.wraps(function)
    def called(self, **arguments):
        schema = SCHEMAS[function.__name__]["inputSchema"]
        if found := problem(schema, arguments, "arguments", schema.get("$defs", {})):
            raise ToolError(f"Invalid arguments for tool {function.__name__}: {found}")
        return function(self, **arguments)

    return called


# ----------------------------------------------------------------------------------------------------
# Times. Two date-times of one zone compare by their clocks, so times are compared in UTC.


zones = functools.cache(zoneinfo.available_timezones)


def zone(name: str) -> zoneinfo.ZoneInfo:
    if name not in zones():
        raise ValueError(f"{name!r} is not an IANA time zone")
    return zoneinfo.ZoneInfo(name)


def read(text: str, place: str) -> datetime:
    """An ISO 8601 time in the zone ``place``, where it is when it has no offset; a date is its midnight."""
    at = datetime.fromisoformat(text).replace(microsecond=0)
    if not 1000 < at.year < 9000:  # What a time can be moved between zones in; bounded() is stricter.
        raise ValueError(f"{text!r} is out of range")
    return at.replace(tzinfo=zone(place)) if at.tzinfo is None else at.astimezone(zone(place))


def bounded(at: datetime) -> datetime:
    if not YEARS[0] <= at.year < YEARS[1]:
        raise ValueError(f"the year {at.year} is out of range")
    return at


def local(when: dict, home: str) -> datetime:
    """A start or an end, in its own zone; a date is its midnight in ``home``, its calendar's zone."""
    return read(when["date"], home) if "date" in when else read(when["dateTime"], when["timeZone"])


def instant(when: dict, home: str) -> datetime:
    return local(when, home).astimezone(UTC)


def words(text: str) -> set[str]:
    """The words of a text that are not in COMMON, without a possessive or a plural's ending."""
    found = {word for word in re.findall(r"\w+", re.sub(r"['’]s?\b", "", text.lower())) if word not in COMMON}
    # parties and party are parti, lunches and lunch are lunch; bus, class and analysis keep their s.
    return {re.sub("(?<=ch|sh|ss)e$|(?<=x)e$", "", re.sub("(?<=..)(ie|y)$", "i", re.sub("(?<=..[^sui])s$", "", word))) for word in found}


def addresses(text: str) -> set[str]:
    return {address.lower() for address in ADDRESS.findall(text)}


def stored(at: datetime, place: str) -> dict:
    """A time as an event keeps it: by the clock of ``place``, with its offset only in the hour a clock shows twice."""
    at = at.astimezone(zone(place))
    return {"dateTime": (at if at.fold else at.replace(tzinfo=None)).isoformat(), "timeZone": place}


def formed(when: dict, home: str) -> None:
    """A ValueError when a start or an end is not written as an event keeps it."""
    if set(when) not in ({"date"}, {"dateTime", "timeZone"}):
        raise ValueError("a start or an end is {date} or {dateTime, timeZone}")
    at = bounded(local(when, home))
    if when != (kept := {"date": at.date().isoformat()} if "date" in when else stored(at, when["timeZone"])):
        raise ValueError(f"the time {when} must be given as {kept}")


def seen(when: dict, home: str, view: str) -> dict:
    """A start or an end as the tools return it, its dateTime in the zone ``view``."""
    return when if "date" in when else {"dateTime": instant(when, home).astimezone(zone(view)).isoformat(), "timeZone": when["timeZone"]}


# ----------------------------------------------------------------------------------------------------
# Repeats (RFC 5545).


def rule(line: str) -> dict[str, str]:
    """An RRULE's parts, or a ValueError that names what the app does not support."""
    if line == LEAP:
        return {"FREQ": "YEARLY"}
    parts = dict(part.partition("=")[::2] for part in line.split(";"))
    if unknown := set(parts) - {"FREQ", "INTERVAL", "COUNT", "UNTIL", "BYDAY", "WKST"}:
        raise ValueError(f"the repeat rule {line!r} has {', '.join(sorted(unknown))}, which is not supported")
    if parts.get("FREQ") not in ("DAILY", "WEEKLY", "MONTHLY", "YEARLY"):
        raise ValueError(f"the repeat rule {line!r} must have FREQ=DAILY, WEEKLY, MONTHLY or YEARLY")
    if "BYDAY" in parts and (parts["FREQ"] not in ("DAILY", "WEEKLY") or set(parts["BYDAY"].split(",")) - set(DAYS)):
        raise ValueError(f"the repeat rule {line!r} has a BYDAY that is not supported: only the weekdays {', '.join(DAYS)}, daily or weekly")
    if parts.get("WKST", "MO") not in DAYS or "COUNT" in parts and "UNTIL" in parts or any(not re.fullmatch(r"0*[1-9][0-9]{0,8}", parts.get(key, "1")) for key in ("INTERVAL", "COUNT")):
        raise ValueError(f"the repeat rule {line!r} is not valid")
    return parts


def stamp(text: str, first: datetime, whole: bool) -> datetime:
    """A date or a date-time as a rule writes it, in UTC."""
    if not re.fullmatch(r"\d{8}" if whole else r"\d{8}T\d{6}Z?", text):
        raise ValueError(f"{text!r} is not {'a date (YYYYMMDD)' if whole else 'a date-time (YYYYMMDDTHHMMSS)'}, as the event's start is")
    at = datetime.fromisoformat(text)
    if not YEARS[0] <= at.year <= YEARS[1]:
        raise ValueError(f"{text!r} is out of range")
    return (at if at.tzinfo else at.replace(tzinfo=first.tzinfo)).astimezone(UTC)


def dates(line: str, first: datetime, whole: bool) -> set[datetime]:
    """The dates or date-times of an RDATE or EXDATE line, in UTC."""
    head, _, body = line.partition(":")
    options = head.split(";")[1:]
    [place] = [option.removeprefix("TZID=") for option in options if option.startswith("TZID=")] or [None]
    if set(options) - {f"TZID={place}", "VALUE=DATE" if whole else "VALUE=DATE-TIME"}:
        raise ValueError(f"{line!r} is not supported for this event")
    return {stamp(text, first.replace(tzinfo=zone(place)) if place else first, whole) for text in body.split(",")}


def redated(event: dict, start: dict, home: str) -> list[str]:
    """A repeating event's rules once it starts at ``start``: its RDATEs and EXDATEs move as far as it does, by the clock."""
    was, now, lines = local(event["start"], home), local(start, home), []
    for line in event["recurrence"]:
        name = re.split("[:;]", line)[0]
        if name in ("RDATE", "EXDATE"):
            by = now.replace(tzinfo=None) - was.replace(tzinfo=None)
            moved = [(at.astimezone(was.tzinfo).replace(tzinfo=None) + by).replace(tzinfo=now.tzinfo) for at in sorted(dates(line, was, "date" in event["start"]))]
            line = f"{name};VALUE=DATE:" + ",".join(f"{at:%Y%m%d}" for at in moved) if "date" in start else f"{name}:" + ",".join(f"{at.astimezone(UTC):%Y%m%dT%H%M%SZ}" for at in moved)
        lines.append(line)
    return lines


def starts(event: dict, home: str, before: datetime) -> list[datetime]:
    """When a repeating event's occurrences start, before the instant ``before``, in its own zone and in order. Its own
    start is always the first one. Each keeps its clock time when the clocks change."""
    first, whole = local(event["start"], home), "date" in event["start"]
    found, without = {first.astimezone(UTC)}, set()
    for line in event["recurrence"]:
        head, _, body = line.partition(":")
        name, *options = head.split(";")
        if name in ("RDATE", "EXDATE"):
            days = dates(line, first, whole)
            found, without = (found | days, without) if name == "RDATE" else (found, without | days)
            continue
        if name != "RRULE" or options:
            raise ValueError(f"{line!r} is not supported: only RRULE, RDATE and EXDATE are")
        parts = rule(body)
        frequency, every, count = parts["FREQ"], int(parts.get("INTERVAL", 1)), int(parts.get("COUNT", 0))
        until = parts.get("UNTIL")
        if until is not None and re.match(r"\d{4}", until) and until[:4] > str(YEARS[1]):  # such as 99991231, for ever
            until = f"{YEARS[1]}1231" + until[8:]
        # A date alone lets that whole day in, for a timed event too.
        last = None if until is None else stamp(until, first, True) + DAY - timedelta(seconds=1) if len(until) == 8 else stamp(until, first, False)
        weekdays = {DAYS.index(code) for code in parts["BYDAY"].split(",")} if "BYDAY" in parts else {first.weekday()} if frequency == "WEEKLY" else set(range(7))
        week = first.date() - DAY * ((first.weekday() - DAYS.index(parts.get("WKST", "MO"))) % 7)
        day, made = first.date(), 1
        while made != count:
            day += DAY
            at = datetime.combine(day, first.time(), first.tzinfo).astimezone(UTC)
            if at >= before or last is not None and at > last:
                break
            steps = {
                "DAILY": (day - first.date()).days, "WEEKLY": (day - week).days // 7,
                "MONTHLY": (day.year - first.year) * 12 + day.month - first.month, "YEARLY": day.year - first.year,
            }[frequency]
            on = day.weekday() in weekdays and (frequency in ("DAILY", "WEEKLY") or day.day == first.day) and (frequency != "YEARLY" or day.month == first.month)
            if body == LEAP:
                on = (day + DAY).month == 3 != day.month
            if steps % every == 0 and on:
                found.add(at)
                made += 1
    return [at.astimezone(first.tzinfo) for at in sorted(found - without) if at < before]


def occurrence(series: dict, start: datetime, home: str) -> dict:
    """The occurrence of a repeating event that starts at ``start``, as long as the first."""
    if "date" in series["start"]:
        length = date.fromisoformat(series["end"]["date"]) - date.fromisoformat(series["start"]["date"])
        begins, ends = {"date": start.date().isoformat()}, {"date": (start.date() + length).isoformat()}
    else:
        length = instant(series["end"], home) - instant(series["start"], home)
        begins, ends = (stored(at, series["start"]["timeZone"]) for at in (start, start.astimezone(UTC) + length))
    changed = {"start": begins, "end": ends, "recurringEventId": series["id"], "originalStartTime": begins}
    return {**{key: value for key, value in series.items() if key != "recurrence"}, **changed, "id": occurrence_id(series["id"], begins, home)}


def occurrence_id(series: str, original: dict, home: str) -> str:
    """Undocumented: what an occurrence's id is made of."""
    return f"{series}_" + (original["date"].replace("-", "") if "date" in original else f"{instant(original, home):%Y%m%dT%H%M%SZ}")


# ----------------------------------------------------------------------------------------------------


def one_of(name: str, value, known) -> None:
    if value not in known:
        raise ValueError(f"{name} must be one of {', '.join(known)}, not {value!r}")


def whole(event: dict, home: str) -> None:
    """A ValueError when an event, of the data or a tool's making, is not one Calendar can hold."""
    kind, free = event.get("eventType", "DEFAULT"), event.get("availability", BUSY)
    one_of("status", event.get("status", "confirmed"), ("confirmed", "tentative", "cancelled"))
    one_of("visibility", event.get("visibility", "default"), VISIBILITIES)
    one_of("availability", free, (FREE, BUSY))
    one_of("eventType", kind, TYPES)
    one_of("colorId", event.get("colorId", "1"), [str(number) for number in range(1, 12)])
    for reminder in event.get("overrideReminders", []):
        one_of("a reminder's method", reminder["method"], ("email", "popup"))
        if not 0 <= reminder["minutes"] <= 40320:
            raise ValueError(f"a reminder is 0 to 40320 minutes before, not {reminder['minutes']}")
    begins, ends = event["start"], event["end"]
    days = "date" in begins
    for when in (begins, ends):
        formed(when, home)
    if set(begins) != set(ends):
        raise ValueError("a start and an end are both dates or both date-times")
    if instant(ends, home) <= instant(begins, home):
        raise ValueError(EMPTY)
    if "recurrence" in event:
        if not event["recurrence"] or not days and begins["timeZone"] != ends["timeZone"]:
            raise ValueError("a repeating event needs a rule and one time zone")
        starts(event, home, instant(begins, home))
    emails = [guest["email"] for guest in event.get("attendees", [])]
    if len(set(emails)) != len(emails) or any(not re.fullmatch(r"[^\s@A-Z]+@[^\s@A-Z]+", email) for email in emails):
        raise ValueError(f"the attendees must be different email addresses: {', '.join(emails)}")
    for guest in event.get("attendees", []):
        one_of("responseStatus", guest.get("responseStatus", "needsAction"), RESPONSES)
    one_day = days and date.fromisoformat(ends["date"]) - date.fromisoformat(begins["date"]) == DAY
    if kind in ("OUT_OF_OFFICE", "FOCUS_TIME") and (days or free == FREE):
        raise ValueError(f"an event of type {kind} cannot be all-day or free")
    if kind == "WORKING_LOCATION":
        place = event.get("workingLocationProperties", {})
        needs = {"HOME_OFFICE": None, "CUSTOM_LOCATION": "customLocationLabel", "OFFICE_LOCATION": "officeLocation"}
        one_of("workingLocationProperties' type", place.get("type"), needs)
        if days and not one_day or free != FREE or event.get("visibility") != "public" or {"customLocationLabel", "officeLocation"} & set(place) != {needs[place["type"]]} - {None}:
            raise ValueError("a working location is public and free, lasts one day when all-day, and has the one location of its type")
    if kind == "BIRTHDAY":
        if not one_day or free != FREE or event.get("visibility") != "private" or {"description", "location", "attendees", "attachments", "conferenceData", "guestPermissions"} & set(event):
            raise ValueError("a birthday is private, free and all of one day, with no description, location, attendees, attachments, conference or guest permissions")
        if "recurringEventId" not in event and event.get("recurrence") != (needed := birthday_rule(begins)):
            raise ValueError(f"a birthday on {begins['date']} must have the recurrence {needed}")


def birthday_rule(start: dict) -> list[str]:
    return [f"RRULE:{LEAP}" if start["date"].endswith("02-29") else "RRULE:FREQ=YEARLY"]


def guests(given: list[dict]) -> list[dict]:
    """Attendees a tool is given, without what only Calendar sets."""
    return [{"responseStatus": "needsAction", **{key: value for key, value in guest.items() if key not in ("id", "organizer", "self", "comment")}, "email": guest["email"].lower()} for guest in given]


def slot_hour(name: str, text: str) -> timedelta:
    if not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]|24:00", text):
        raise ToolError(f'{name} must be "HH:mm" (24-hour format), not {text!r}')
    return timedelta(hours=int(text[:2]), minutes=int(text[3:]))


class Calendar(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        schema = data_schema()
        if found := problem(schema, self.state, "the data", schema["$defs"]):
            raise ValueError(found)
        self.calendars = {calendar["id"]: calendar for calendar in self.state["calendars"]}
        if len(self.calendars) != len(self.state["calendars"]) or self.calendars.get(self.state["user"], {}).get("accessRole") != "owner":
            raise ValueError("each calendar has an id of its own, and one, owned, has the user's")
        if not self.calendars[self.state["user"]]["listed"]:
            raise ValueError("the user's primary calendar cannot be off their list")
        ids = set()
        for home, calendar in self.calendars.items():
            if home != home.lower():
                raise ValueError(f"{home}: a calendar's id is in lower case")
            zone(calendar["timeZone"])
            for event in calendar["events"]:
                try:
                    self.consistent(calendar, event)
                except (ValueError, KeyError) as error:
                    raise ValueError(f"{home}: the event {event.get('id') or event.get('originalStartTime')}: {type(error).__name__}: {error}") from error
                key = event.get("id") or occurrence_id(event["recurringEventId"], event["originalStartTime"], calendar["timeZone"])
                if key in ids:
                    raise ValueError(f"{home}: two events are {key}")
                ids.add(key)

    def consistent(self, calendar: dict, event: dict) -> None:
        home, changed = calendar["timeZone"], "recurringEventId" in event
        if re.search(r"^$|_[0-9]{8}(T[0-9]{6}Z)?$", event.get("id", "x")):
            raise ValueError("its id is empty, or of the form an occurrence's is")
        if changed == ("id" in event) or changed != ("originalStartTime" in event) or changed and "recurrence" in event:
            raise ValueError("an event has an id, and a changed occurrence only recurringEventId and originalStartTime")
        for key in ("created", "updated"):
            datetime.strptime(event[key], "%Y-%m-%dT%H:%M:%SZ")
        if changed:
            series = next((other for other in calendar["events"] if other.get("id") == event["recurringEventId"] and "recurrence" in other), None)
            formed(event["originalStartTime"], home)
            original = instant(event["originalStartTime"], home)
            if series is None or set(series["start"]) != set(event["originalStartTime"]) or original not in starts(series, home, original + timedelta(seconds=1)):
                raise ValueError("it is an occurrence of no repeating event of its calendar")
            if event.get("status") == "cancelled" and "start" not in event:
                return
        if "summary" not in event:
            raise ValueError("it has no summary")
        whole(event, home)
        if event.get("organizer", {}).get("email") in self.calendars:
            raise ValueError("it belongs on its organizer's calendar, without an organizer")
        for guest, own in event.get("copies", {}).items():
            if guest == calendar["id"] or guest not in {attendee["email"] for attendee in event.get("attendees", [])} or "recurrence" in event and {"start", "end"} & set(own):
                raise ValueError(f"its copy for {guest} is not a guest's, or moves a repeating event")
            whole({**event, **own}, home)

    def calendar(self, name: str | None, write: bool = False) -> dict:
        """The calendar with an id, the primary one when there is none."""
        found = self.calendars.get(self.state["user"] if name in (None, "primary") else name.lower())
        if found is None or found["accessRole"] == "none":
            raise ToolError("Not Found")
        if write and ROLES.index(found["accessRole"]) < ROLES.index("writerWithoutPrivateAccess"):
            raise ToolError("You need to have writer access to this calendar.")  # Undocumented: the words.
        return found

    def on(self, calendar: dict) -> Iterator[tuple[dict, dict, dict]]:
        """What is on a calendar, its own events and the ones its person is invited to: the calendar that holds each, the
        event as held, and as this calendar has it. A cancelled series' occurrences are cancelled, and a cancelled
        occurrence is otherwise like the others."""
        home = calendar["id"]
        for place in self.state["calendars"]:
            cancelled, series = set(), {event["id"]: event for event in place["events"] if "recurrence" in event}
            for event in sorted(place["events"], key=lambda event: "recurringEventId" in event):
                full = event
                if "start" not in event:
                    full = {**occurrence(series[event["recurringEventId"]], local(event["originalStartTime"], place["timeZone"]), place["timeZone"]), **event}
                if place is calendar:
                    has = dict(full)
                elif any(guest["email"] == home for guest in full.get("attendees", [])):
                    has = {**{key: value for key, value in full.items() if key not in PRIVATE}, **event.get("copies", {}).get(home, {}), "organizer": {"email": place["id"]}}
                else:
                    continue
                if "recurringEventId" in event:
                    has["id"] = occurrence_id(event["recurringEventId"], event["originalStartTime"], place["timeZone"])
                    if event["recurringEventId"] in cancelled:
                        has["status"] = "cancelled"
                elif has.get("status") == "cancelled":
                    cancelled.add(event["id"])
                yield place, event, has

    def between(self, calendar: dict, after: datetime, before: datetime) -> list[dict]:
        """A calendar's events that end after one instant and start before another. Undocumented for the connector: that
        a cancelled one is left out, and a repeating one spelled out, an occurrence at a time."""
        found, home = [], calendar["timeZone"]
        for place, event, has in self.on(calendar):
            if has.get("status") == "cancelled":
                continue
            if "recurrence" in has:
                changed = {instant(other["originalStartTime"], home) for other in place["events"] if other.get("recurringEventId") == event["id"]}
                found += [occurrence(has, start, home) for start in starts(has, home, before) if start.astimezone(UTC) not in changed]
            else:
                found.append(has)
        return [event for event in found if instant(event["end"], home) > after and instant(event["start"], home) < before]

    def find(self, calendar: dict, event_id: str) -> tuple[dict, dict | None, dict]:
        """An event on a calendar, as on() gives it; what holds an occurrence like all the others is None."""
        events = list(self.on(calendar))
        for found in events:
            if found[2]["id"] == event_id:
                return found
        series, _, at = event_id.rpartition("_")
        for place, _, has in events:
            if has["id"] == series and "recurrence" in has and re.fullmatch(r"\d{8}(T\d{6}Z)?", at):
                try:
                    before = bounded(datetime.fromisoformat(at).replace(tzinfo=UTC)) + 2 * DAY
                except ValueError:
                    break
                changed = {instant(other["originalStartTime"], calendar["timeZone"]) for other in place["events"] if other.get("recurringEventId") == series}
                for start in starts(has, calendar["timeZone"], before):
                    if start.astimezone(UTC) in changed:  # One this person is not invited to.
                        continue
                    if (found := occurrence(has, start, calendar["timeZone"]))["id"] == event_id:
                        return place, None, found
        raise ToolError("Not Found")

    # ------------------------------------------------------------------------------------------------
    # What the tools return.

    def detailed(self, calendar: dict, event: dict) -> bool:
        """Whether the user sees an event's details, not only when it is."""
        role, visibility = calendar["accessRole"], event.get("visibility", "default")
        invited = any(guest["email"] == self.state["user"] for guest in event.get("attendees", []))
        return role in ("writer", "owner") or visibility == "public" or role != "freeBusyReader" and (visibility == "default" or invited)

    def shown(self, calendar: dict, event: dict, view: str | None = None) -> dict:
        """An event of a calendar as the tools return it, its times in the zone ``view``. Undocumented: that the zone is
        the calendar's when none is asked for (the API's rule), and that a busy event says so."""
        home, me = calendar["timeZone"], calendar["id"]
        host = event.get("organizer", {"email": me})
        full = {"status": "confirmed", "eventType": "DEFAULT", "availability": BUSY, "creator": host, **event, "organizer": host}
        full |= {key: seen(event[key], home, view or home) for key in ("start", "end", "originalStartTime") if key in event}
        for key in ("creator", "organizer"):
            full[key] = {**full[key], **({"self": True} if full[key]["email"] == me else {})}
        if "attendees" in event:
            hidden = host["email"] != me and event.get("guestPermissions", {}).get("guestsCanSeeGuests") is False
            full["attendees"] = [
                {**guest, **({"organizer": True} if guest["email"] == host["email"] else {}), **({"self": True} if guest["email"] == me else {})}
                for guest in event["attendees"] if not hidden or guest["email"] == me
            ]
        return {key: full[key] for key in (FIELDS if self.detailed(calendar, event) else BARE) if key in full}

    def matching(self, events: list[dict], text: str) -> list[dict]:
        """The events, as shown, whose title, description, location or attendees hold every word of a text."""
        return [event for event in events if all(word in self.text(event) for word in text.lower().split())]

    def text(self, event: dict) -> str:
        """What the searches read of an event, in lower case."""
        guests = [guest.get(key, "") for guest in event.get("attendees", []) for key in ("displayName", "email")]
        return "\n".join([*(event.get(key, "") for key in ("summary", "description", "location")), *guests]).lower()

    def page(self, name: str, items: list, size: int, token: str | None, request: list) -> dict:
        """One page of a list, as {name: items, nextPageToken}. A token holds only for the request that gave it.
        Undocumented: its form."""
        if size < 1:
            raise ToolError(f"pageSize must be at least 1, not {size}")
        mark, start = hashlib.sha256(repr(request).encode()).hexdigest()[:12], 0
        if token:
            if not (found := re.fullmatch(rf"([0-9]{{1,9}})\.{mark}", token)):
                raise ToolError("Invalid pageToken: it must be the nextPageToken of the same request's previous page.")
            start = int(found[1])
        end = start + size
        return {name: items[start:end], **({"nextPageToken": f"{end}.{mark}"} if end < len(items) else {})}

    @property
    def place(self) -> str:
        """The user's time zone. Undocumented: that it is their primary calendar's."""
        return self.calendars[self.state["user"]]["timeZone"]

    @property
    def now(self) -> datetime:
        """The start of the run's date, where the user is. Undocumented: the real one's is the moment of the call."""
        return datetime.combine(self.today, time(), zone(self.place))

    def given(self, name: str, text: str, place: str | None) -> datetime:
        """A time a tool is given, in the zone it names or the user's."""
        try:
            return bounded(read(text, place or self.place))
        except ValueError as error:
            raise ToolError(f"Invalid {name}: {error}") from error

    def zoned(self, place: str | None) -> str | None:
        """A zone a tool is given, once it is known to be one."""
        if place is not None:
            try:
                zone(place)
            except ValueError as error:
                raise ToolError(f"Invalid timeZone: {error}") from error
        return place

    # ------------------------------------------------------------------------------------------------
    # The tools that read.

    @tool
    def list_calendars(self, pageSize=100, pageToken=None):
        calendars = [{key: calendar[key] for key in ("id", "summary", "description", "timeZone") if key in calendar} for calendar in self.state["calendars"] if calendar["listed"]]
        return self.page("calendars", calendars, min(pageSize, 250), pageToken, [])

    @tool
    def list_events(self, eventTypeFilter=None, eventType=None, calendarId=None, pageSize=100, pageToken=None, startTime=None, endTime=None, timeZone=None, orderBy="default", fullText=""):
        calendar, view = self.calendar(calendarId), self.zoned(timeZone)
        after = self.now if startTime is None else self.given("startTime", startTime, view)
        before = after + 7 * DAY if endTime is None else self.given("endTime", endTime, view)
        if before.astimezone(UTC) <= after.astimezone(UTC):
            raise ToolError(EMPTY)
        kinds = {"DEFAULT" if kind == "EVENT_TYPE_UNSPECIFIED" else kind for kind in eventType or eventTypeFilter or LISTED}
        orders = {"default": None, "startTime": False, "startTimeDesc": True, "lastModified": False}
        if orderBy not in orders or kinds - set(TYPES):
            raise ToolError(f"Invalid orderBy: {orderBy!r}" if orderBy not in orders else f"Invalid eventTypeFilter: {sorted(kinds - set(TYPES))}")
        events = [event for event in self.between(calendar, after.astimezone(UTC), before.astimezone(UTC)) if event.get("eventType", "DEFAULT") in kinds]
        if calendar["accessRole"] == "freeBusyReader":  # Undocumented: that their free events are not there at all.
            events = [event for event in events if event.get("availability", BUSY) == BUSY]
        # Undocumented: the default order, the data's.
        if orderBy != "default":
            events.sort(key=lambda event: event["updated"] if orderBy == "lastModified" else instant(event["start"], calendar["timeZone"]), reverse=orders[orderBy])
        events = self.matching([self.shown(calendar, event, view) for event in events], fullText)
        updated = max((event["updated"] for event in calendar["events"]), default=None)
        about = {key: calendar[key] for key in ("summary", "description") if key in calendar} | ({"updated": updated} if updated else {})
        request = [calendar["id"], sorted(kinds), startTime, endTime, timeZone, orderBy, fullText]
        return {
            **about, "timeZone": calendar["timeZone"], "accessRole": calendar["accessRole"], "defaultReminders": calendar.get("defaultReminders", []),
            **self.page("events", events, min(pageSize, 250), pageToken, request),
        }

    @tool
    def get_event(self, eventId, calendarId=None):
        calendar = self.calendar(calendarId)
        return self.shown(calendar, self.find(calendar, eventId)[2])

    @tool
    def search_events(self, query, pageSize=20, pageToken=None):
        """Google searches by meaning, which no fixed code does. Undocumented, the app's choice: an event is found by any
        whole word of the query that is not in COMMON, singular or plural, in its title, description, location or
        attendees; those with the most of the words come first, then by start. Undocumented: which occurrences of a
        repeating event it finds; the app gives the event once, with its rule."""
        if not query.strip() or len(query.encode()) > 10240:
            raise ToolError("Invalid query: it must hold a character that is not a space, and at most 10240 UTF-8 bytes")
        calendar = self.calendar(None)
        events = [self.shown(calendar, has) for _, _, has in self.on(calendar) if has.get("status") != "cancelled"]
        # An address asked for is one word, so that its domain does not find everybody there.
        wanted = words(ADDRESS.sub(" ", query)) | addresses(query)
        ranked = [(-len(wanted & (words(self.text(event)) | addresses(self.text(event)))), instant(event["start"], calendar["timeZone"]), event) for event in events]
        found = [event for score, _, event in sorted(ranked, key=lambda rank: rank[:2]) if score]
        return self.page("events", found, min(pageSize, 50), pageToken, [query])

    @tool
    def suggest_time(self, attendeeEmails, startTime, endTime, timeZone=None, durationMinutes=30, preferences=None):
        """Undocumented: that a slot is all of a free stretch, the earliest first; that the preferred hours are strict,
        each day's, and must end after they start; that without them every hour will do, working hours or not; that only the people named count; and
        that an invitation keeps one busy until it is declined."""
        place, preferences = self.zoned(timeZone) or self.place, preferences or {}
        after, before = (self.given(name, text, place) for name, text in (("startTime", startTime), ("endTime", endTime)))
        if before.astimezone(UTC) <= after.astimezone(UTC):
            raise ToolError(EMPTY)
        opens, closes = slot_hour("startHour", preferences.get("startHour", "00:00")), slot_hour("endHour", preferences.get("endHour", "24:00"))
        most = preferences.get("pageSize", 5)
        if closes <= opens or durationMinutes < 1 or most < 1:
            raise ToolError("endHour must be after startHour" if closes <= opens else "durationMinutes and pageSize must be at least 1")
        taken, omitted = [], []
        for email in dict.fromkeys(email.lower() for email in attendeeEmails):
            if (calendar := self.calendars.get(email)) is None or calendar["accessRole"] == "none":
                omitted.append(email)
                continue
            for event in self.between(calendar, after.astimezone(UTC), before.astimezone(UTC)):
                declined = any(guest["email"] == email and guest.get("responseStatus") == "declined" for guest in event.get("attendees", []))
                if event.get("availability", BUSY) == BUSY and not declined:
                    taken.append((instant(event["start"], calendar["timeZone"]), instant(event["end"], calendar["timeZone"])))
        taken.sort()
        # The hours that will do, day by day; days with no gap between them are one stretch.
        stretches, day = [], after.date()
        while day <= before.date():
            start, end = ((datetime.combine(day, time()) + hour).replace(tzinfo=zone(place)).astimezone(UTC) for hour in (opens, closes))
            start, end = max(start, after.astimezone(UTC)), min(end, before.astimezone(UTC))
            if start < end and not (preferences.get("excludeWeekends") and day.weekday() > 4):
                stretches.append((stretches.pop()[0] if stretches and stretches[-1][1] == start else start, end))
            day += DAY
        slots = []
        for start, end in stretches:
            for busy, free in [*((busy, free) for busy, free in taken if busy < end), (end, end)]:
                if busy - start >= timedelta(minutes=durationMinutes):
                    slots.append((start, busy))
                start = max(start, free)
        shown = [{name: {"dateTime": at.astimezone(zone(place)).isoformat(), "timeZone": place} for name, at in (("start", start), ("end", end))} for start, end in slots[:most]]
        return {"timeSlots": shown, "omittedAttendees": omitted}

    # ------------------------------------------------------------------------------------------------
    # The tools that change something.

    def changes(self, given: dict) -> dict:
        """What create_event and update_event are given alike, as an event's fields."""
        change = {key: given[key] for key in ("summary", "description", "location", "visibility", "colorId", "availability", "overrideReminders", "useDefaultReminders") if given.get(key) is not None}
        if change.get("availability") == "AVAILABILITY_UNSPECIFIED":
            change["availability"] = BUSY
        if change.get("useDefaultReminders") and "overrideReminders" in change:
            raise ToolError("useDefaultReminders cannot be true when overrideReminders are specified")
        if "overrideReminders" in change:
            change["useDefaultReminders"] = False
        elif "useDefaultReminders" in change:
            change["overrideReminders"] = []
        if meet := given.get("googleMeetUrl"):
            change["conferenceData"] = {"solutionName": "Google Meet", "videoEntryPoint": {"uri": meet if "://" in meet else f"https://meet.google.com/{meet}"}}
        elif given.get("addGoogleMeetUrl"):
            change["conferenceData"] = {}
        return change

    def meet(self, change: dict) -> None:
        """Gives a change that asks for a new Meet its link, once the change is known to be made."""
        if change.get("conferenceData") == {}:
            code = f"{self.new_number():010d}".translate(str.maketrans("0123456789", "abcdefghij"))
            change["conferenceData"] = {"solutionName": "Google Meet", "videoEntryPoint": {"uri": f"https://meet.google.com/{code[:3]}-{code[3:7]}-{code[7:]}"}}

    def valid(self, event: dict, calendar: dict) -> dict:
        try:
            whole(event, calendar["timeZone"])
        except ValueError as error:
            raise ToolError(str(error)) from error
        return event

    @property
    def stamped(self) -> str:
        return f"{self.now.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"

    @tool
    def create_event(self, summary, startTime, endTime, calendarId=None, timeZone=None, allDay=False, recurrenceData=None, attendees=None, attendeeEmails=None, attachments=None, guestPermissions=None, eventType="DEFAULT", workingLocationProperties=None, notificationLevel=None, **given):
        calendar, place = self.calendar(calendarId, write=True), self.zoned(timeZone) or self.place
        times = [self.given(name, text, place) for name, text in (("startTime", startTime), ("endTime", endTime))]
        start, end = ({"date": at.date().isoformat()} if allDay else stored(at, place) for at in times)
        kind = "DEFAULT" if eventType == "EVENT_TYPE_UNSPECIFIED" else eventType
        if kind == "FROM_GMAIL":
            raise ToolError("An event of type FROM_GMAIL cannot be created.")
        needed = {"WORKING_LOCATION": {"visibility": "public", "availability": FREE}, "BIRTHDAY": {"visibility": "private", "availability": FREE}}.get(kind, {})
        invited = guests([*(attendees or []), *({"email": email} for email in attendeeEmails or [])])
        me = self.state["user"]
        if calendar["id"] == me and {guest["email"] for guest in invited} - {me} and me not in {guest["email"] for guest in invited}:
            invited.append({"email": me, "responseStatus": "accepted"})
        event = {"created": self.stamped, "updated": self.stamped, "summary": summary, "start": start, "end": end, "useDefaultReminders": True, **needed, **self.changes({"summary": summary, **given})}
        extra = {"recurrence": recurrenceData, "attendees": invited, "attachments": attachments, "guestPermissions": guestPermissions, "creator": {"email": me} if calendar["id"] != me else None}
        event |= {key: value for key, value in extra.items() if value}
        if kind != "DEFAULT":
            event["eventType"] = kind
        if (kind == "WORKING_LOCATION") != (workingLocationProperties is not None):
            raise ToolError("workingLocationProperties are for an event of type WORKING_LOCATION, which needs them")
        if workingLocationProperties is not None:
            type_ = workingLocationProperties.get("type", "HOME_OFFICE")
            event["workingLocationProperties"] = {**workingLocationProperties, "type": "HOME_OFFICE" if type_.endswith("UNSPECIFIED") else type_, "timeZone": place}
        self.meet(self.valid(event, calendar))
        used = {event.get("id") for calendar in self.calendars.values() for event in calendar["events"]}
        event["id"] = next(name for name in iter(lambda: f"event{self.new_number():05d}", None) if name not in used)
        calendar["events"].append(event)
        return self.shown(calendar, event)

    def held(self, calendar: dict, event_id: str) -> tuple[dict, dict, dict]:
        """An event to change, as find() gives it, an occurrence like all the others becoming an event of its own."""
        place, event, has = self.find(calendar, event_id)
        if has.get("status") == "cancelled":
            raise ToolError("Resource has been deleted")
        if calendar["accessRole"] == "writerWithoutPrivateAccess" and not self.detailed(calendar, has):
            raise ToolError("You need to have writer access to this calendar.")
        if event is None:
            [series] = [other for other in place["events"] if other.get("id") == has["recurringEventId"]]
            start = local(has["originalStartTime"], place["timeZone"])
            event = copy.deepcopy(occurrence(series, start, place["timeZone"]))
            del event["id"]
        return place, event, has

    def keep(self, place: dict, event: dict) -> None:
        """Puts an occurrence held() made an event of its own in the data."""
        if not any(event is other for other in place["events"]):
            place["events"].append(event)

    def moved(self, has: dict, startTime: str | None, endTime: str | None, timeZone: str | None, allDay: bool | None, home: str) -> dict:
        """An event's new start and end, by what update_event is given. Undocumented: that a time zone alone keeps the
        moment, not the time by the clock, and changes nothing of an all-day event."""
        was = "date" in has["start"]
        if allDay is not None and None in (startTime, endTime):
            raise ToolError("startTime and endTime must be provided when allDay is set")
        days = was if allDay is None else allDay
        # A time is where it is said to be, or the user is, and is kept by the event's own zone unless one is named.
        keep = timeZone or (self.place if was else has["start"]["timeZone"])
        start, end = (None if text is None else self.given(name, text, timeZone) for name, text in (("startTime", startTime), ("endTime", endTime)))
        if days:
            if any(at is not None and at.time() != time() for at in (start, end)) and was and allDay is None:
                raise ToolError("The event is all-day: set allDay to false to give it times.")
            length = date.fromisoformat(has["end"]["date"]) - date.fromisoformat(has["start"]["date"]) if was else None
            first = date.fromisoformat(has["start"]["date"]) if start is None else start.date()
            last = end.date() if end is not None else first + length if start is not None else date.fromisoformat(has["end"]["date"])
            return {"start": {"date": first.isoformat()}, "end": {"date": last.isoformat()}}
        begins, ends = (None, None) if was else (instant(has["start"], home), instant(has["end"], home))
        if end is None:
            end = ends if start is None else start.astimezone(UTC) + (ends - begins)
        return {"start": stored(begins if start is None else start, keep), "end": stored(end, keep)}

    @tool
    def update_event(self, eventId, calendarId=None, startTime=None, endTime=None, timeZone=None, allDay=None, addedAttendees=None, addedAttendeeEmails=None, removedAttendeeEmails=None, addedAttachments=None, removedAttachmentFileUrls=None, guestPermissions=None, notificationLevel=None, **given):
        calendar, timeZone = self.calendar(calendarId, write=True), self.zoned(timeZone)
        place, event, has = self.held(calendar, eventId)
        home, me = calendar["timeZone"], calendar["id"]
        organizes = has.get("organizer", {"email": me})["email"] == me
        change = self.changes(given)
        if (startTime, endTime, allDay) != (None, None, None) or timeZone is not None and "date" not in has["start"]:
            change |= self.moved(has, startTime, endTime, timeZone, allDay, home)
        if addedAttendees or addedAttendeeEmails or removedAttendeeEmails:
            new = guests([*(addedAttendees or []), *({"email": email} for email in addedAttendeeEmails or [])])
            gone, present = {email.lower() for email in removedAttendeeEmails or []}, {guest["email"] for guest in has.get("attendees", [])}
            if gone - present:
                raise ToolError(f"Not an attendee: {', '.join(sorted(gone - present))}")
            # Undocumented: the real one may pass over someone already invited, and an attachment that is not there.
            if again := {guest["email"] for guest in new} & (present - gone):
                raise ToolError(f"Already an attendee: {', '.join(sorted(again))}")
            change["attendees"] = [*(guest for guest in has.get("attendees", []) if guest["email"] not in gone), *new]
        if addedAttachments or removedAttachmentFileUrls:
            if absent := set(removedAttachmentFileUrls or []) - {file["fileUrl"] for file in has.get("attachments", [])}:
                raise ToolError(f"Not an attachment: {', '.join(sorted(absent))}")
            change["attachments"] = [*(file for file in has.get("attachments", []) if file["fileUrl"] not in (removedAttachmentFileUrls or [])), *(addedAttachments or [])]
        if guestPermissions:
            change["guestPermissions"] = {**has.get("guestPermissions", {}), **guestPermissions}
        # A guest changes only their own copy, but for what the organizer lets them do.
        allowed = {"guestsCanInviteOthers": True, "guestsCanModify": False, **has.get("guestPermissions", {})}
        shared = organizes or allowed["guestsCanModify"]
        if not shared and (guestPermissions or removedAttendeeEmails or "attendees" in change and not allowed["guestsCanInviteOthers"]):
            raise ToolError("Shared properties can only be changed by the organizer of the event.")
        own = {} if place is calendar else {key: value for key, value in change.items() if key in PRIVATE or not shared and key != "attendees"}
        if "start" in own and "recurrence" in has:  # Undocumented: Calendar may move a guest's copy alone.
            raise ToolError("A repeating event can only be moved by its organizer.")
        kind = has.get("eventType", "DEFAULT")
        if refused := set(change) - CHANGEABLE.get(kind, set(change)):
            raise ToolError(f"An event of type {kind} cannot change its {', '.join(sorted(refused))}.")
        if "recurrence" in has and change.get("start", has["start"]) != has["start"]:
            # Undocumented: that its RDATEs and EXDATEs move with it, while an RRULE stays as it is, but a birthday's.
            change["recurrence"] = birthday_rule(change["start"]) if kind == "BIRTHDAY" else redated(has, change["start"], home)
        self.valid({**has, **change}, calendar)
        if "recurringEventId" in has and "visibility" in change:
            # A stricter one is every occurrence's, and one less strict is ignored (concepts/sharing, "Visibility and recurring events").
            if VISIBILITIES.index(wanted := change.pop("visibility")) > VISIBILITIES.index(has.get("visibility", "default")):
                self.restrict(place, event, wanted, None if place is calendar or shared else me)
                has |= {"visibility": wanted, "updated": self.stamped}
            own.pop("visibility", None)
        if not change:
            return self.shown(calendar, has)
        self.meet(own if "conferenceData" in own else change)
        self.keep(place, event)
        everyones = {key: value for key, value in change.items() if key not in own}
        # Undocumented: that a repeating event's changed occurrences take its changes where they were still like it, and are lost when it is moved.
        others = [other for other in place["events"] if other.get("recurringEventId") == event.get("id", "") and "start" in other]
        if any(everyones.get(key, event[key]) != event[key] for key in ("start", "end")):
            place["events"][:] = [other for other in place["events"] if other.get("recurringEventId") != event.get("id", "")]
        for other in others:
            other.update({key: copy.deepcopy(value) for key, value in everyones.items() if key not in ("start", "end", "attendees") and other.get(key) == event.get(key)})
            if "attendees" in everyones:  # An answer to one occurrence makes its list another, so each takes the guests added and removed.
                stay = [guest for guest in other.get("attendees", []) if guest["email"] not in gone]
                other["attendees"] = stay + [dict(guest) for guest in new if guest["email"] not in {one["email"] for one in stay}]
        event.update(copy.deepcopy(everyones))
        mine = event.get("copies", {}).get(me, {})
        for one in (event, *others):
            invited = {guest["email"] for guest in one.get("attendees", [])}
            copies = one.pop("copies", {})
            was = copies.get(me, {})
            copies = {guest: {key: value for key, value in kept.items() if key in PRIVATE or key not in everyones} for guest, kept in copies.items()}
            copies[me] = {**copies.get(me, {}), **{key: value for key, value in own.items() if one is event or was.get(key) == mine.get(key)}}
            if copies := {guest: kept for guest, kept in copies.items() if kept and guest in invited}:
                one["copies"] = copies
        event["updated"] = self.stamped
        # Not looked up again: a guest who may change the event may have taken themselves off it.
        return self.shown(calendar, {**has, **change, **own, "updated": self.stamped})

    def restrict(self, place: dict, event: dict, wanted: str, guest: str | None) -> None:
        """Sets the visibility of the repeating event an occurrence is of, and of all its occurrences; on a guest's
        copies alone when one is named."""
        series = event["recurringEventId"]
        for one in (event, *(other for other in place["events"] if other is not event and series in (other.get("id"), other.get("recurringEventId")) and "start" in other)):
            if guest is None:
                one["visibility"] = wanted
                for kept in one.get("copies", {}).values():
                    kept.pop("visibility", None)
            elif any(invited["email"] == guest for invited in one.get("attendees", [])):
                one.setdefault("copies", {}).setdefault(guest, {})["visibility"] = wanted
            one["updated"] = self.stamped

    @tool
    def delete_event(self, eventId, calendarId=None, notificationLevel=None):
        """The event stays, cancelled, as get_event shows it. A guest's is gone from their calendar only."""
        calendar = self.calendar(calendarId, write=True)
        place, event, _ = self.held(calendar, eventId)
        self.keep(place, event)
        (event if place is calendar else event.setdefault("copies", {}).setdefault(calendar["id"], {}))["status"] = "cancelled"
        event["updated"] = self.stamped
        return self.shown(calendar, self.find(calendar, eventId)[2])

    @tool
    def respond_to_event(self, eventId, responseStatus, calendarId=None, responseComment=None, notificationLevel=None):
        """The answer of the person whose calendar it is, on every copy; for a repeating event, on every occurrence."""
        if responseStatus not in RESPONSES[1:]:
            raise ToolError(f"responseStatus must be one of {', '.join(RESPONSES[1:])}, not {responseStatus!r}")
        calendar = self.calendar(calendarId, write=True)
        place, event, has = self.held(calendar, eventId)
        if not any(guest["email"] == calendar["id"] for guest in has.get("attendees", [])):
            raise ToolError(f"{calendar['id']} is not an attendee of the event.")
        self.keep(place, event)
        for one in (event, *(other for other in place["events"] if other.get("recurringEventId") == event.get("id", ""))):
            for guest in one.get("attendees", []):
                if guest["email"] == calendar["id"]:
                    guest |= {"responseStatus": responseStatus, **({} if responseComment is None else {"comment": responseComment})}
            one["updated"] = self.stamped
        return self.shown(calendar, self.find(calendar, eventId)[2])
