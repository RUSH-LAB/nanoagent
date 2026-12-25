"""Outlook: one person's mail and calendar at work, and their colleagues' free time, through ms-365-mcp-server.

The tools (connector.json, 29 of its 380) are those https://github.com/Softeria/ms-365-mcp-server 0.208.0 (MIT, see LICENSE) lists by itself
for its calls to Microsoft Graph. Changed there: an argument or field this app does not support is left out and refused by name; contentBytes
and isRead, which its descriptions and Graph use but its schema forgets, are added; SendResponse and SaveToSentItems lose a default of false
that Graph does not have (it is true); null is left out; of its instructions, what is about other apps. As there, keys and options may be in
any case, a body's fields may be given beside it, and an error of Graph is {"error": "Microsoft Graph API error: ..."}.

The rules are Graph's, read on 2026-12-25 under https://learn.microsoft.com/en-us/graph/:

  * api/resources/message, mailfolder, message-*, user-sendmail, user-list-messages: 10 mails a page; a list has every folder's, also Deleted
    Items; orderby with filter needs the same properties first; moving, and so deleting, gives a mail a new id; a reply goes to replyTo, else
    from; a comment or a body, not both; only a draft's text and recipients can be changed; a due date needs a start date;
  * search-query-parameter and KQL's own page: words alone are looked for in from, subject and body; two of one property are either, all else
    is both; dates are UTC; the newest first;
  * api/resources/event, recurrencepattern, recurrencerange, user-list-events, user-list-calendarview, user-post-events, event-*: a list has
    series, a view their occurrences; times are in UTC unless ``timezone`` says; invitations, updates and cancellations are sent by themselves;
    only the organizer cancels; an occurrence stays between the days of its neighbours; a new time cannot be proposed when the organizer does not allow it; others' answers show only to the organizer;
  * api/calendar-getschedule: 0 free or working elsewhere, 1 tentative, 2 busy, 3 out of office.

What those pages leave open, and the choice made here:

  * now is midnight at the start of the run's date in the mailbox's zone. Nothing arrives and nobody answers during a run;
  * a blank text and an empty list count as left out, but for an update that gives one empty list and nothing else, which empties it. Beside
    another change, a blank for what holds something is refused;
  * mails are newest first, events by start; users and folders are all given. In filter: and, or, not, the comparisons, contains,
    startswith, endswith and categories/any(c:c eq 'x'), on the properties of FILTERS, whatever the case of a text;
  * a search of plain words, without operators, keeps the mails with most of them. A property's value may be the beginning of a word. AND binds
    before OR. size, kind, a date in words and more than 1,000 characters are refused, and so is search with filter, orderby or skip;
  * a body is given as text, HTML turned into it. A quoted mail follows the comment. Subjects get RE: and FW: once. A reply goes to who
    ``Message`` says, when it says; reply-all leaves the person out;
  * a mail moved becomes <id>.1, .2 and so on; a folder's id is its well-known name. No subfolders. Only a draft can be in Drafts;
  * an event that starts on a day its pattern does not have starts on the first it has; a 31st is a shorter month's last day. Changing when a
    series is drops the changes to its occurrences, and with any meeting its attendees' answers; changing only how long it goes on keeps both.
    A start or end given as it was, in another zone, is no change. A series ends in the zone it starts in. Attendees added to a series or
    removed from it are so in its changed occurrences too. An occurrence is <id>.<its date>;
  * an attendee may change only showAs, reminder, importance, sensitivity and categories, on their own calendar. An unanswered invitation shows
    as tentative; a declined or cancelled one stays, as free;
  * a colleague's schedule is their ``busy`` and the person's own meetings with them, by their answer, tentative when it
    is not known; what is private has no subject. An attachment's content is
    given only where the data has it. A filter on the start of events compares in UTC. A view spans 5 years, a schedule 62 days at most.

The data file: ``user`` {name, address, timeZone, and maybe jobTitle, department, officeLocation, mobilePhone, workingHours {daysOfWeek,
startTime, endTime}}; ``people``, the colleagues: the same but timeZone, and maybe ``busy`` [{start, end, and maybe status, subject,
location, private}], without their meetings with the person; ``folders`` [{id, name}], beside Inbox, Drafts, Sent Items, Deleted Items, Junk
Email and Archive; ``messages``: {id, folder, at (by the mailbox's clock, as 2026-12-21T09:14:05), from, to, subject, body}, and maybe cc,
bcc (not of a mail received), replyTo, unread, draft, html (the body is HTML), quoted (what follows it), conversation (by default the id's),
importance, categories, flag, attachments [{name, contentType, size, contentBytes}]; ``events``: {id, subject, start, end}, both {dateTime
by that zone's clock, timeZone}, and maybe allDay, location, body, html, organizer (of an invitation), attendees [{address, type,
response}], showAs, sensitivity, importance, categories, reminder (minutes), onlineMeeting (a link), noProposals, cancelled, recurrence as
Graph has it, and changes {an occurrence's date: what differs, or null when it is deleted}; and ``notices``, the messages the calendar sent
to others, at first mostly []: {event, kind, to, comment, proposed}. A person is ``Name <address>`` or an address.
"""

import base64
import copy
import json
import re
import zoneinfo
from calendar import monthrange
from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime, time, timedelta
from html.parser import HTMLParser
from itertools import pairwise
from urllib.parse import parse_qs, urlencode

from apps import App, ToolError, has, hits, problem, terms

FOLDERS = {"inbox": "Inbox", "drafts": "Drafts", "sentitems": "Sent Items", "deleteditems": "Deleted Items", "junkemail": "Junk Email", "archive": "Archive"}
WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
NTH = ("first", "second", "third", "fourth", "last")
SHOWN = ("free", "tentative", "busy", "oof", "workingElsewhere")
SLOT = {"free": 0, "workingElsewhere": 0, "tentative": 1, "busy": 2, "oof": 3}
MAILBOX = r"[\w!#$%&'*+/=?^`{|}~-]+(?:\.[\w!#$%&'*+/=?^`{|}~-]+)*@[\w-]+(?:\.[\w-]+)+"
DAY = timedelta(days=1)
LONGEST = 1000  # Characters of a search.
# Windows' names of the zones asked for most, from Unicode CLDR's windowsZones.xml; others must be given by their IANA name.
WINDOWS = {
    "Hawaiian": "Pacific/Honolulu", "Alaskan": "America/Anchorage", "Pacific": "America/Los_Angeles", "US Mountain": "America/Phoenix", "Mountain": "America/Denver",
    "Central": "America/Chicago", "Eastern": "America/New_York", "Atlantic": "America/Halifax", "Newfoundland": "America/St_Johns", "SA Pacific": "America/Bogota",
    "E. South America": "America/Sao_Paulo", "Argentina": "America/Buenos_Aires", "GMT": "Europe/London", "Greenwich": "Atlantic/Reykjavik", "W. Europe": "Europe/Berlin",
    "Central Europe": "Europe/Budapest", "Romance": "Europe/Paris", "Central European": "Europe/Warsaw", "GTB": "Europe/Bucharest", "FLE": "Europe/Kiev", "Israel": "Asia/Jerusalem",
    "Turkey": "Europe/Istanbul", "South Africa": "Africa/Johannesburg", "Egypt": "Africa/Cairo", "Russian": "Europe/Moscow", "Arab": "Asia/Riyadh", "Arabian": "Asia/Dubai",
    "India": "Asia/Calcutta",
    "SE Asia": "Asia/Bangkok", "China": "Asia/Shanghai", "Singapore": "Asia/Singapore", "Taipei": "Asia/Taipei", "Tokyo": "Asia/Tokyo", "Korea": "Asia/Seoul",
    "W. Australia": "Australia/Perth", "AUS Eastern": "Australia/Sydney", "New Zealand": "Pacific/Auckland",
}
ZONES = zoneinfo.available_timezones()

# The properties a filter or an order may name, and what they hold.
MAIL_FILTERS = {
    "subject": str, "bodyPreview": str, "from/emailAddress/address": str, "from/emailAddress/name": str, "sender/emailAddress/address": str, "sender/emailAddress/name": str,
    "importance": str, "conversationId": str, "parentFolderId": str, "flag/flagStatus": str, "isRead": bool, "isDraft": bool, "hasAttachments": bool,
    "receivedDateTime": datetime, "sentDateTime": datetime, "createdDateTime": datetime, "lastModifiedDateTime": datetime, "categories": list,
}
EVENT_FILTERS = {
    "subject": str, "bodyPreview": str, "location/displayName": str, "organizer/emailAddress/address": str, "organizer/emailAddress/name": str, "showAs": str, "importance": str,
    "sensitivity": str, "type": str, "seriesMasterId": str, "responseStatus/response": str, "isAllDay": bool, "isCancelled": bool, "isOrganizer": bool,
    "start/dateTime": datetime, "end/dateTime": datetime, "categories": list,
}
USER_FILTERS = dict.fromkeys(("displayName", "mail", "userPrincipalName", "jobTitle", "department", "officeLocation"), str)
FILTERS = {"message": MAIL_FILTERS, "event": EVENT_FILTERS, "user": USER_FILTERS}
SELECTED = {
    "message": "id createdDateTime lastModifiedDateTime receivedDateTime sentDateTime hasAttachments subject bodyPreview importance parentFolderId conversationId isRead isDraft webLink "
    "categories body sender from toRecipients ccRecipients bccRecipients replyTo flag".split(),
    "event": "id subject bodyPreview body start end originalStartTimeZone originalEndTimeZone isAllDay location organizer isOrganizer attendees responseStatus showAs sensitivity importance "
    "categories isReminderOn reminderMinutesBeforeStart isCancelled isOnlineMeeting onlineMeeting allowNewTimeProposals type seriesMasterId originalStart recurrence webLink".split(),
    "user": "id displayName mail userPrincipalName jobTitle department officeLocation mobilePhone".split(),
}


# ----------------------------------------------------------------------------------------------------
# The data file.


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


TEXT, FLAG, WHOLE = {"type": "string"}, {"type": "boolean"}, {"type": "integer"}
FILLED = TEXT | {"pattern": r"\S"}
ID = TEXT | {"pattern": r"^[A-Za-z0-9_-]+$"}
CLOCK = TEXT | {"pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$"}
WHEN = shape({"dateTime": CLOCK, "timeZone": TEXT})
LEVEL = {"enum": ["low", "high"]}
HOURS = shape({"daysOfWeek": many({"enum": list(WEEK)}), "startTime": TEXT | {"pattern": r"^\d{2}:\d{2}$"}, "endTime": TEXT | {"pattern": r"^\d{2}:\d{2}$"}})
WORK = {**dict.fromkeys(("jobTitle", "department", "officeLocation", "mobilePhone"), FILLED), "workingHours": HOURS}
FILE = shape({"name": FILLED, "contentType": FILLED, "size": WHOLE | {"minimum": 0}}, contentBytes=TEXT)
MESSAGE = shape(
    {"id": TEXT | {"pattern": r"^[A-Za-z0-9_-]+(\.[1-9][0-9]*)?$"}, "folder": TEXT, "at": CLOCK, "from": TEXT, "to": many(TEXT), "subject": TEXT, "body": TEXT},
    cc=many(TEXT), bcc=many(TEXT), replyTo=many(TEXT), unread=FLAG, draft=FLAG, html=FLAG, quoted=TEXT, conversation=ID, importance=LEVEL, categories=many(FILLED),
    flag=shape({"flagStatus": {"enum": ["flagged", "complete"]}}, startDateTime=WHEN, dueDateTime=WHEN), attachments=many(FILE),
)
PATTERN = shape(
    {"type": {"enum": ["daily", "weekly", "absoluteMonthly", "relativeMonthly", "absoluteYearly", "relativeYearly"]}, "interval": WHOLE | {"minimum": 1, "maximum": 999}},
    daysOfWeek=many({"enum": list(WEEK)}) | {"minItems": 1}, firstDayOfWeek={"enum": list(WEEK)}, dayOfMonth=WHOLE | {"minimum": 1, "maximum": 31},
    month=WHOLE | {"minimum": 1, "maximum": 12}, index={"enum": list(NTH)},
)
RANGE = shape({"type": {"enum": ["endDate", "noEnd", "numbered"]}, "startDate": TEXT}, endDate=TEXT, numberOfOccurrences=WHOLE | {"minimum": 1, "maximum": 999})
# What each kind of pattern and range has beside its type and interval or startDate.
PARTS = {
    "daily": set(), "weekly": {"daysOfWeek", "firstDayOfWeek"}, "absoluteMonthly": {"dayOfMonth"}, "relativeMonthly": {"daysOfWeek", "index"},
    "absoluteYearly": {"dayOfMonth", "month"}, "relativeYearly": {"daysOfWeek", "index", "month"}, "endDate": {"endDate"}, "noEnd": set(), "numbered": {"numberOfOccurrences"},
}
RESPONSES = ("none", "tentativelyAccepted", "accepted", "declined")
# What an occurrence may have otherwise than its series.
DIFFERENT = {
    "subject": TEXT, "start": WHEN, "end": WHEN, "allDay": FLAG, "location": TEXT, "body": TEXT, "html": FLAG,
    "attendees": many(shape({"address": TEXT}, type={"enum": ["required", "optional", "resource"]}, response={"enum": list(RESPONSES)})),
    "showAs": {"enum": [*SHOWN, None]}, "sensitivity": {"enum": ["normal", "personal", "private", "confidential"]}, "importance": {"enum": ["low", "normal", "high"]},
    "categories": many(FILLED), "reminder": {"type": ["integer", "null"], "minimum": 0}, "onlineMeeting": FILLED, "noProposals": FLAG, "cancelled": FLAG,
}
NEEDED = {"id": ID, "subject": TEXT, "start": WHEN, "end": WHEN}
EVENT = shape(
    NEEDED, **{key: value for key, value in DIFFERENT.items() if key not in NEEDED},
    organizer=TEXT, recurrence=shape({"pattern": PATTERN, "range": RANGE}), changes={"type": "object"},
)
BUSY = shape({"start": WHEN, "end": WHEN}, status={"enum": list(SHOWN)}, subject=TEXT, location=TEXT, private=FLAG)
NOTICE = shape(
    {"event": TEXT, "kind": {"enum": ["invitation", "update", "cancellation", "accepted", "tentativelyAccepted", "declined"]}, "to": many(TEXT)},
    comment=TEXT, proposed=shape({"start": WHEN, "end": WHEN}),
)
DATA = shape({
    "user": shape({"name": FILLED, "address": TEXT, "timeZone": TEXT}, **WORK), "people": many(shape({"name": FILLED, "address": TEXT}, **WORK, busy=many(BUSY))),
    "folders": many(shape({"id": ID, "name": FILLED})), "messages": many(MESSAGE), "events": many(EVENT), "notices": many(NOTICE),
})
# Whose change is nobody else's business: a copy's own, and what an attendee may change.
OWN = {"showAs", "reminder", "categories", "importance", "sensitivity"}


# ----------------------------------------------------------------------------------------------------
# Errors, and arguments as Graph reads them.


def graph(status: str, code: str, message: str) -> ToolError:
    """An error of Graph as the connector passes it on."""
    said = json.dumps({"error": {"code": code, "message": message}}, ensure_ascii=False)
    return ToolError(json.dumps({"error": f"Microsoft Graph API error: {status} - {said}"}, ensure_ascii=False))


def bad(message: object) -> ToolError:
    return graph("400 Bad Request", "ErrorInvalidRequest", str(message))


def tidy(schema: dict, value: object) -> object:
    """A value with the schema's own spelling of its keys and options, without nulls and OData's annotations."""
    if schema.get("type") == "object":
        if isinstance(value, str) and value.lstrip().startswith("{"):
            try:
                value = json.loads(value)
            except (ValueError, RecursionError):
                return value
        if isinstance(value, dict):
            known = {key.casefold(): key for key in schema["properties"]}
            named = [(known.get(key.casefold(), key), item) for key, item in value.items() if item is not None and not key.startswith("@odata.")]
            return {key: tidy(schema["properties"].get(key, {}), item) for key, item in named}
    if schema.get("type") == "array" and isinstance(value, list):
        return [tidy(schema["items"], item) for item in value]
    if "enum" in schema and isinstance(value, str):
        return next((option for option in schema["enum"] if option.casefold() == value.strip().casefold()), value)
    return value


def filled(value: object) -> object:
    """A value without the blank texts, empty lists and empty objects in it, which count as left out."""
    if isinstance(value, dict):
        return {key: kept for key, item in value.items() if (kept := filled(item)) not in ("", [], {})}
    if isinstance(value, list):
        return [kept for item in value if (kept := filled(item)) not in ("", [], {})]
    return "" if isinstance(value, str) and not value.strip() else value


# ----------------------------------------------------------------------------------------------------
# People, texts and times. All raise ValueError.


def person(text: str) -> tuple[str, str]:
    """The name, maybe blank, and the address of ``Name <address>`` or an address."""
    name, bracket, inside = text.strip().rpartition("<")
    if not re.fullmatch(MAILBOX, inside.removesuffix(">")) or bool(bracket) != inside.endswith(">") or re.search(r"[<>\n]", name):
        raise ValueError(f"{text!r:.80} is not an email address, such as anna@contoso.com")
    return name.strip().strip('"').strip(), inside.removesuffix(">")


def address(text: str) -> str:
    return person(text)[1].lower()


class Plain(HTMLParser):
    """The text of an HTML body."""

    def __init__(self) -> None:
        super().__init__()
        self.found, self.hidden = [], 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        self.hidden += tag in ("style", "script", "title")
        if tag in ("br", "p", "div", "li", "tr", "table", "ul", "ol", "h1", "h2", "h3", "h4", "hr", "blockquote"):
            self.found.append("\n")
        elif tag in ("td", "th"):
            self.found.append(" ")

    def handle_endtag(self, tag: str) -> None:
        self.hidden = max(0, self.hidden - (tag in ("style", "script", "title")))
        if tag in ("p", "div", "table", "ul", "ol", "h1", "h2", "h3", "h4", "blockquote"):
            self.found.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.found.append(re.sub(r"\s+", " ", data))


def plain(html: str) -> str:
    parser = Plain()
    parser.feed(html)
    parser.close()
    lines = [" ".join(line.split()) for line in "".join(parser.found).split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def zone(name: str) -> zoneinfo.ZoneInfo:
    known = WINDOWS.get(name.removesuffix(" Standard Time"), name) if name.endswith(" Standard Time") else name
    if known not in ZONES:
        raise ValueError(f"the time zone {name!r:.60} is not supported: use its IANA name, such as America/New_York, or UTC")
    return zoneinfo.ZoneInfo(known)


def moment(text: str) -> datetime:
    """An ISO 8601 date or time, without a zone when it has none."""
    try:
        at = datetime.fromisoformat(text.strip())
    except ValueError:
        at = None
    if at is None or not re.match(r"\d{4}-\d\d-\d\d", text.strip()) or not 1900 <= at.year < 2200:
        raise ValueError(f"{text!r:.60} is not a time in ISO 8601 form, such as 2026-12-28T15:00:00, between 1900 and 2200")
    return at.replace(microsecond=0)


def instant(text: str) -> datetime:
    """A time in UTC, which it is in when it says nothing."""
    at = moment(text)
    return at.replace(tzinfo=UTC) if at.tzinfo is None else at.astimezone(UTC)


def clock(when: dict) -> datetime:
    return datetime.fromisoformat(when["dateTime"])


def utc(when: dict) -> datetime:
    return clock(when).replace(tzinfo=zone(when["timeZone"])).astimezone(UTC)


def stamp(at: datetime) -> str:
    return f"{at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"


def given_time(given: dict, name: str) -> dict:
    """A time the agent gave, as the data keeps it."""
    if set(given) != {"dateTime", "timeZone"}:
        raise ValueError(f"{name} must have both dateTime and timeZone")
    at, place = moment(given["dateTime"]), zone(given["timeZone"])
    if at.tzinfo is not None:
        if at.utcoffset() != at.astimezone(place).utcoffset():
            raise ValueError(f"{name}: the offset in {given['dateTime']!r:.60} is not that of the time zone {given['timeZone']}: give the dateTime without an offset")
        at = at.replace(tzinfo=None)
    return {"dateTime": at.isoformat(), "timeZone": given["timeZone"]}


# ----------------------------------------------------------------------------------------------------
# Repeats: the dates of a series.


def nth(year: int, month: int, days: list[str], index: str) -> date:
    """The first, ..., or last day of a month that is one of ``days``."""
    fits = [day for number in range(1, monthrange(year, month)[1] + 1) if WEEK[(day := date(year, month, number)).weekday()] in days]
    return fits[NTH.index(index) if index != "last" else -1]


def falls(pattern: dict, first: date, day: date) -> bool:
    """Whether a series that starts on ``first`` has an occurrence on ``day``, by its pattern."""
    kind, every = pattern["type"], pattern["interval"]
    if kind == "daily":
        return (day - first).days % every == 0
    if kind == "weekly":
        week = first - DAY * ((first.weekday() - WEEK.index(pattern["firstDayOfWeek"])) % 7)
        return WEEK[day.weekday()] in pattern["daysOfWeek"] and (day - week).days // 7 % every == 0
    if kind.endswith("Yearly"):
        if day.month != pattern["month"] or (day.year - first.year) % every:
            return False
    elif ((day.year - first.year) * 12 + day.month - first.month) % every:
        return False
    if kind.startswith("absolute"):
        return day.day == min(pattern["dayOfMonth"], monthrange(day.year, day.month)[1])
    return day == nth(day.year, day.month, pattern["daysOfWeek"], pattern["index"])


def dates(recurrence: dict, last: date) -> Iterator[date]:
    """The dates of a series' occurrences up to ``last``."""
    pattern, span = recurrence["pattern"], recurrence["range"]
    first = day = date.fromisoformat(span["startDate"])
    last, left = min(last, date.fromisoformat(span.get("endDate", "2200-01-01"))), span.get("numberOfOccurrences", -1)
    while day <= last and left:
        if falls(pattern, first, day):
            left -= 1
            yield day
        day += DAY


def repeated(given: dict, starts: date) -> dict:
    """A recurrence the agent gave for an event that starts on ``starts``, with its defaults and only the parts its types have."""
    pattern, span = dict(given.get("pattern", {})), dict(given.get("range", {}))
    span.setdefault("startDate", starts.isoformat())
    for part, name in ((pattern, "recurrence.pattern"), (span, "recurrence.range")):
        part |= {key: int(value) for key, value in part.items() if isinstance(value, float) and value.is_integer()}
        if part.get("type") not in PARTS:
            raise ValueError(f"{name}.type is required: one of {', '.join(kind for kind in PARTS if (kind in ('endDate', 'noEnd', 'numbered')) == name.endswith('range'))}")
        part_of = PARTS[part["type"]]
        for key in set(part) - part_of - {"type", "interval", "startDate"}:
            del part[key]
        part.update({key: value for key, value in (("firstDayOfWeek", "sunday"), ("index", "first")) if key in part_of and key not in part})
        if lacks := sorted(part_of - set(part)):
            raise ValueError(f"{name} of type {part['type']} needs {', '.join(lacks)}")
    if wrong := problem(EVENT["properties"]["recurrence"], made := {"pattern": pattern, "range": span}, "recurrence", {}):
        raise ValueError(wrong)
    for key in ("startDate", "endDate"):
        if key in span:
            span[key] = moment(span[key]).date().isoformat()
    if span["startDate"] != starts.isoformat():
        raise ValueError(f"recurrence.range.startDate {span['startDate']} must be the date the event starts on, {starts.isoformat()}")
    return made


# ----------------------------------------------------------------------------------------------------
# Search and filter. Each is read into a test of one item; both raise ValueError. A query is never run as code.

Test = Callable[[dict], bool]


def either(tokens: list, leaf: Callable, signs: tuple[str, str, str], near: bool, deep: int = 0) -> Test:
    """The test of ``tokens``, a stack: leaves joined by and, or, not and brackets. ``leaf`` takes one from it and gives what it is
    about and its test. ``near``: two beside each other are joined, by or when they are about the same."""
    if deep > 30:
        raise ValueError("the query has too many brackets")
    conjunction, disjunction, negation = signs

    def one() -> tuple[str | None, Test]:
        if not tokens or tokens[-1] in (conjunction, disjunction, ")"):
            raise ValueError("the query is not complete: something is missing beside an operator or a bracket")
        denied = False
        while tokens and tokens[-1] == negation:
            tokens.pop()
            denied = not denied
        if tokens and tokens[-1] == "(":
            tokens.pop()
            about, test = None, either(tokens, leaf, signs, near, deep + 1)
            if not tokens or tokens.pop() != ")":
                raise ValueError("the query has a ( without its )")
        elif not tokens:
            raise ValueError(f"the query ends after {negation}")
        else:
            about, test = leaf(tokens, deep)
        return (None, lambda item: not test(item)) if denied else (about, test)

    options = []
    while True:
        joined = [one()]
        groups = [[joined[0][1]]]
        while tokens and tokens[-1] not in (disjunction, ")"):
            beside = tokens[-1] != conjunction
            if beside and not near:
                raise ValueError(f"{str(tokens[-1])!r:.60} is not expected there: join conditions with {conjunction} or {disjunction}")
            if not beside:
                tokens.pop()
            about, test = one()
            if beside and about and about == joined[-1][0]:
                groups[-1].append(test)
            else:
                groups.append([test])
            joined.append((about, test))
        options.append(groups)
        if not tokens or tokens[-1] == ")":
            return lambda item: any(all(any(test(item) for test in group) for group in groups) for groups in options)
        tokens.pop()


def whole(tokens: list, leaf: Callable, signs: tuple[str, str, str], near: bool) -> Test:
    test = either(tokens, leaf, signs, near)
    if tokens:
        raise ValueError("the query has a ) without its (")
    return test


def within(item: dict, path: str) -> object:
    for key in path.split("/"):
        item = item.get(key) if isinstance(item, dict) else None
    return item


ORDERS = {
    "eq": lambda one, other: one == other, "ne": lambda one, other: one != other, "gt": lambda one, other: one > other,
    "ge": lambda one, other: one >= other, "lt": lambda one, other: one < other, "le": lambda one, other: one <= other,
}
MATCHES = {"contains": lambda text, part: part in text, "startswith": str.startswith, "endswith": str.endswith}


def filtering(query: str, known: dict[str, type]) -> tuple[Test, list[str]]:
    """The test an OData filter is, and the properties it names, in order."""
    tokens = re.findall(r"'(?:[^']|'')*'|[(),]|[^\s(),']+|'", query)[::-1]
    named = []

    def take(what: str) -> str:
        if not tokens:
            raise ValueError(f"the filter ends where {what} is expected")
        return tokens.pop()

    def expect(sign: str) -> None:
        if (found := take(sign)) != sign:
            raise ValueError(f"the filter has {found!r:.60} where {sign} is expected")

    def text(what: str) -> str:
        if not re.fullmatch(r"'.+'", found := take(what), re.DOTALL):
            raise ValueError(f"{what} must be a text in single quotes, not {found!r:.60}")
        return found[1:-1].replace("''", "'").casefold()

    def field(path: str) -> str:
        if path not in known:
            hint = "; look for a recipient or a body with search" if known is MAIL_FILTERS else ""
            raise ValueError(f"filter on {path!r:.60} is not supported. It may name {', '.join(known)}{hint}")
        named.append(path)
        return path

    def leaf(tokens: list, deep: int) -> tuple[None, Test]:
        path = take("a property")
        if path in MATCHES:
            expect("(")
            path, match = field(take("a property")), MATCHES[path]
            expect(",")
            part = text("what to look for")
            expect(")")
            if known[path] is not str:
                raise ValueError(f"{path} is not a text")
            return None, lambda item: match((within(item, path) or "").casefold(), part)
        if path == "categories/any":
            expect("(")
            name = take("c:c").partition(":")
            if name[0] != name[2]:
                raise ValueError("the filter on categories must be categories/any(c:c eq 'name')")
            expect("eq")
            part = text("a category")
            expect(")")
            field("categories")
            return None, lambda item: part in [category.casefold() for category in item["categories"]]
        kind, order = known[field(path)], take("an operator")
        if order not in ORDERS or kind is list or kind is not datetime and order not in ("eq", "ne"):
            raise ValueError(f"filter {path} {order!r:.60} is not supported: use {'any' if kind is list else ', '.join(ORDERS) if kind is datetime else 'eq or ne'}")
        literal = take("a value")
        if literal == "null":
            return None, lambda item: ORDERS[order](within(item, path), None) if order in ("eq", "ne") else False
        if kind is bool:
            if literal not in ("true", "false"):
                raise ValueError(f"{path} is true or false, not {literal!r:.60}")
            return None, lambda item: ORDERS[order](within(item, path), literal == "true")
        if kind is str:
            tokens.append(literal)
            value = text(f"the value of {path}")
            return None, lambda item: ORDERS[order]((within(item, path) or "").casefold(), value)
        at = instant(literal.strip("'"))
        return None, lambda item: ORDERS[order](instant(within(item, path)), at)

    return whole(tokens, leaf, ("and", "or", "not"), False), named


PROPERTIES = {
    "from": ("from",), "to": ("to",), "cc": ("cc",), "bcc": ("bcc",), "recipients": ("to", "cc", "bcc"), "participants": ("from", "to", "cc", "bcc"),
    "subject": ("subject",), "body": ("body",), "attachment": ("attachment",), "hasattachment": bool, "hasattachments": bool, "importance": str, "received": datetime, "sent": datetime,
}
UNSUPPORTED = ("size", "kind", "category", "isread", "isflagged", "folder", "conversationid", "filename", "filetype", "near", "onear")
KQL = re.compile(r"""\s*(?:([()])|([A-Za-z]+)[ ]?(:|<=|>=|=|<|>)|("[^"]*"|(?<![^\s(:=])'[^']*'(?![^\s)]))|([+-])(?=[\w"(])|([^\s()"]+)|("))""")


def searching(query: str) -> tuple[Test, list[str]]:
    """The test a KQL query is, of a mail's texts, and the plain words to rank by when it has no operator."""
    if len(query) > LONGEST:
        raise ValueError(f"the search is longer than {LONGEST} characters: look for a few words")
    query = re.sub("[\u201c\u201d]", '"', query).strip().replace('\\"', '"')
    if len(query) > 1 and query[0] == query[-1] == '"' and ('"' not in (inside := query[1:-1]) or inside.rstrip()[-1:] == '"' or re.match(r'\w+[:=<>]+\s*"', inside)):
        query = inside
    tokens, at = [], 0
    while at < len(query.rstrip()):
        found = KQL.match(query, at)
        bracket, name, order, phrase, sign, word, _ = found.groups()
        at = found.end()
        if name and name.lower() in UNSUPPORTED:
            raise ValueError(f"search by {name} is not supported. It may name {', '.join(PROPERTIES)}; with filter, a mail's other properties")
        if name and name.lower() not in PROPERTIES:  # Such as RE:invent or https://...
            found = re.compile(r'\s*([^\s()"]+)').match(query, found.start())
            tokens.append(found[1])
            at = found.end()
        elif name:
            tokens.append((name.lower(), order))
        elif sign:
            tokens += ["NOT"] if sign == "-" else []
        elif bracket or phrase or word:
            tokens.append(bracket or (f'"{phrase[1:-1]}"' if phrase else word))
            clause = re.fullmatch(r'"([A-Za-z]+)([:=])\s*(.+)"', tokens[-1])
            if clause and clause[1].lower() in PROPERTIES:  # Each clause in its own quotes.
                tokens[-1:] = [(clause[1].lower(), clause[2]), f'"{clause[3]}"']
        else:
            raise ValueError('the search has a " without the other: put "the whole search" in double quotes, and a phrase in it in \\"escaped\\" ones')

    def leaf(tokens: list, deep: int, about: tuple | None = None) -> tuple[str | None, Test]:
        token = tokens.pop()
        if isinstance(token, tuple):
            name, order = token
            if not tokens or not isinstance(tokens[-1], str) or tokens[-1] == ")":
                raise ValueError(f"the search has nothing after {name}{order}")
            if tokens[-1] == "(" and isinstance(PROPERTIES[name], tuple):
                tokens.pop()
                test = either(tokens, lambda tokens, deep: leaf(tokens, deep, token), ("AND", "OR", "NOT"), True, deep + 1)
                if not tokens or tokens.pop() != ")":
                    raise ValueError("the search has a ( without its )")
                return name, test
            return name, valued(name, order, tokens.pop())
        if about:
            return about[0], valued(*about, token)
        return None, worded(("from", "subject", "body"), token, token.endswith("*"))

    def worded(keys: tuple, value: str, start: bool) -> Test:
        value = value.replace("*", "")
        asked = [value] if value.startswith('"') and terms(value) else terms(value)
        return lambda texts: all(has(term, *(text for key in keys for text in texts[key]), start=start) for term in asked)

    def valued(name: str, order: str, value: str) -> Test:
        kind, said = PROPERTIES[name], value.strip('"').strip()
        if isinstance(kind, tuple):
            if order not in (":", "="):
                raise ValueError(f"search {name}{order} is not supported: use {name}:value")
            if not terms(said) and said != "*":
                raise ValueError(f"the search has nothing to look for after {name}{order}")
            return (lambda texts: any(text for key in kind for text in texts[key])) if said == "*" else worded(kind, value, value[0] != '"' or "*" in value)
        if kind is not datetime:
            options = {"true": True, "yes": True, "1": True, "false": False, "no": False, "0": False} if kind is bool else {"low": "low", "normal": "normal", "medium": "normal", "high": "high"}
            if order not in (":", "=") or said.lower() not in options:
                raise ValueError(f"search {name}{order}{said:.40} is not supported: use {name}: and one of {', '.join(options)}")
            return lambda texts: texts["importance" if kind is str else "hasattachment"] == options[said.lower()]
        begins, _, ends = said.partition("..")
        (since, _), (_, until) = period(begins), period(ends or begins)
        if ends and order not in (":", "="):
            raise ValueError(f"search {name}{order}{said:.60}: a range goes with {name}:")
        tests = {
            ":": lambda at: since <= at < until, "<": lambda at: at < since, ">=": lambda at: at >= since, ">": lambda at: at >= until, "<=": lambda at: at < until,
        }
        return lambda texts: tests[order.replace("=", ":") if order == "=" else order](texts["at"])

    operators = {"AND", "OR", "NOT", "("}
    if not tokens or all(token in operators | {")"} for token in tokens if isinstance(token, str)) and not any(isinstance(token, tuple) for token in tokens):
        raise ValueError("the search holds no word")
    loose = []
    if not operators & {token for token in tokens if isinstance(token, str)}:
        kept = []
        for token in tokens:
            (kept if isinstance(token, tuple) or kept and isinstance(kept[-1], tuple) or token.endswith("*") else loose).append(token)
        tokens = kept
    return whole(tokens[::-1], leaf, ("AND", "OR", "NOT"), True) if tokens else lambda texts: True, loose


def period(text: str) -> tuple[datetime, datetime]:
    """When a date or a time a search names begins and ends, in UTC."""
    if american := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text):
        text = f"{american[3]}-{int(american[1]):02}-{int(american[2]):02}"
    try:
        at = instant(text)
    except ValueError:
        raise ValueError(f"the search has the date {text!r:.60}: use 2026-12-21, or 2026-12-01..2026-12-21 for a range") from None
    return at, at + (DAY if len(text.strip()) == 10 else timedelta(seconds=1))


# ----------------------------------------------------------------------------------------------------


class Outlook(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        user = self.state["user"]
        self.zone, self.me = zone(user["timeZone"]), address(user["address"])
        self.now = datetime.combine(self.today, time())
        self.people = {address(known["address"]): known for known in (user, *self.state["people"])}
        if len(self.people) != len(self.state["people"]) + 1 or any(known["address"] != person(known["address"])[1] for known in self.people.values()):
            raise ValueError("people: two have the same address, or one is not an address alone")
        for known in self.people.values():
            for busy in known.get("busy", []):
                if not utc(busy["start"]) < utc(busy["end"]):
                    raise ValueError(f"{known['name']}: a busy time ends before it starts")
            if (hours := known.get("workingHours")) and not time.fromisoformat(hours["startTime"]) < time.fromisoformat(hours["endTime"]):
                raise ValueError(f"{known['name']}: the working hours end before they start")
        self.folders = FOLDERS | {folder["id"]: folder["name"] for folder in self.state["folders"]}
        if len({name.casefold() for name in self.folders.values()}) != len(FOLDERS) + len(self.state["folders"]):
            raise ValueError("folders: two have the same id or name")
        self.messages = {message["id"]: message for message in self.state["messages"]}
        if len({name.split(".")[0] for name in self.messages}) != len(self.state["messages"]):
            raise ValueError("messages: two have the same id")
        for message in self.state["messages"]:
            self.check_message(message)
        self.events = {event["id"]: event for event in self.state["events"]}
        if len(self.events) != len(self.state["events"]):
            raise ValueError("events: two have the same id")
        for event in self.state["events"]:
            self.check_event(event)
        for notice in self.state["notices"]:
            for who in notice["to"]:
                person(who)

    def check_message(self, message: dict) -> None:
        name, draft = f"message {message['id']}", message.get("draft", False)
        if message["folder"] not in self.folders:
            raise ValueError(f"{name}: there is no folder {message['folder']!r}")
        if moment(message["at"]) > self.now:
            raise ValueError(f"{name} is from after the start of the run's date")
        for who in (message["from"], *(who for key in ("to", "cc", "bcc", "replyTo") for who in message.get(key, []))):
            person(who)
        own = address(message["from"]) == self.me
        if draft and (not own or message["folder"] not in ("drafts", "deleteditems")) or not draft and message["folder"] == "drafts":
            raise ValueError(f"{name}: Drafts holds drafts and nothing else, and a draft is the person's own, there or in Deleted Items")
        if message.get("bcc") and not own:
            raise ValueError(f"{name}: a mail received does not show its bcc")
        self.check_flag(message.get("flag", {}))
        for attached in message.get("attachments", []):
            if "contentBytes" in attached and len(base64.b64decode(attached["contentBytes"], validate=True)) != attached["size"]:
                raise ValueError(f"{name}: {attached['name']} is not of its size")

    def check_flag(self, flag: dict) -> None:
        if "dueDateTime" in flag and "startDateTime" not in flag:
            raise ValueError("a flag with a dueDateTime needs its startDateTime too")
        if flag.get("flagStatus") != "flagged" and len(flag) > 1:
            raise ValueError("only a flag whose flagStatus is flagged has dates")
        dates = [utc(flag[key]) for key in ("startDateTime", "dueDateTime") if key in flag]
        if dates != sorted(dates):
            raise ValueError("the flag's dueDateTime is before its startDateTime")

    def check_event(self, event: dict) -> None:
        """A ValueError when an event, or one of its occurrences, is not one Outlook can hold."""
        self.check_times(event)
        guests = [address(guest["address"]) for guest in event.get("attendees", [])]
        if "organizer" in event:
            if address(event["organizer"]) == self.me:
                raise ValueError(f"event {event['id']}: an event of the person's own has no organizer")
        if "recurrence" not in event:
            if "changes" in event:
                raise ValueError(f"event {event['id']} has changes and no recurrence")
        else:
            starts = clock(event["start"]).date()
            if event["recurrence"] != repeated(event["recurrence"], starts):
                raise ValueError(f"event {event['id']}: its recurrence must be {json.dumps(repeated(event['recurrence'], starts))}")
            if next(dates(event["recurrence"], starts), None) != starts:
                raise ValueError(f"event {event['id']} starts on {starts}, a day its recurrence does not have")
            if event["start"]["timeZone"] != event["end"]["timeZone"]:
                raise ValueError(f"event {event['id']}: a series starts and ends in the same time zone")
            changes = event.get("changes", {})
            for day, change in changes.items():
                if change is not None:
                    if wrong := problem(shape({}, **DIFFERENT), change, f"event {event['id']}, {day}", {}):
                        raise ValueError(wrong)
                    self.check_times(self.occurrence(event, date.fromisoformat(day).isoformat()))
                    guests += [address(guest["address"]) for guest in change.get("attendees", [])]
                    self.check_guests(event | change)
            self.check_order(event, changes)
        self.check_guests(event)

    def check_order(self, event: dict, changes: dict) -> None:
        """A ValueError when a change is of no occurrence, or an occurrence is moved to the day of its neighbour or past it."""
        place = zone(event["start"]["timeZone"])

        def held(day: str) -> date | None:
            if not (found := self.occurrence(event, day)):
                return None
            return clock(found["start"]).date() if found.get("allDay") else utc(found["start"]).astimezone(place).date()

        moved = {day: held(day) for day in changes}
        days = [day.isoformat() for day in dates(event["recurrence"], max([*map(date.fromisoformat, changes), *filter(None, moved.values())], default=date.min))]
        if odd := set(changes) - set(days):
            raise ValueError(f"event {event['id']} has no occurrence on {sorted(odd)[0]}")
        kept = [(day, on) for day in days if (on := moved.get(day, date.fromisoformat(day)))]
        for (one, on), (other, after) in pairwise(kept):
            if on >= after:
                why = "one cannot be moved to the day of the one before or after it, or past it"
                raise ValueError(f"Modified occurrence is crossing or overlapping adjacent occurrence: {one} would be on {on} and {other} on {after}; {why}")

    def check_guests(self, event: dict) -> None:
        guests = {address(guest["address"]): guest for guest in event.get("attendees", [])}
        if len(guests) != len(event.get("attendees", [])):
            raise ValueError(f"event {event['id']} has an attendee twice")
        if ("organizer" in event) != (self.me in guests):
            raise ValueError(f"event {event['id']}: the person is an attendee of an invitation, which has an organizer, and of nothing else")
        if "organizer" in event and any("response" in guest for who, guest in guests.items() if who != self.me):
            raise ValueError(f"event {event['id']}: only the organizer sees other attendees' responses")

    def check_times(self, event: dict) -> None:
        begins, ends = event["start"], event["end"]
        for when in (begins, ends):
            zone(when["timeZone"])
            moment(when["dateTime"])
        if event.get("allDay") and (begins["timeZone"] != ends["timeZone"] or clock(begins).time() != time() or clock(ends).time() != time() or not clock(begins) < clock(ends)):
            raise ValueError(f"an all-day event starts at midnight and ends at midnight of a later day, in the same time zone, not {begins['dateTime']} to {ends['dateTime']}")
        if utc(ends) < utc(begins):
            raise ValueError(f"the end {ends['dateTime']} ({ends['timeZone']}) is before the start {begins['dateTime']} ({begins['timeZone']}): give both")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        schema = tool["inputSchema"]
        given = tidy(schema, {key.lstrip("$"): value for key, value in arguments.items()})
        fields = schema["properties"].get("body", {}).get("properties")
        if fields is None:
            return {key: value for key, value in given.items() if not isinstance(value, str) or value.strip() or key in schema.get("required", [])}
        body = given.get("body", {})
        if "body" in fields and isinstance(body, dict) and body and set(body) <= {"content", "contentType"}:
            body = {"body": body}
        beside = tidy(schema["properties"]["body"], {key: value for key, value in given.items() if key not in schema["properties"]})
        if isinstance(body, dict) and beside and set(beside) <= set(fields):
            given = {key: value for key, value in given.items() if key in schema["properties"]}
            body = tidy(schema["properties"]["body"], beside | body)
        return given | {"body": body} if "body" in given or beside else given

    def new_id(self, letter: str, known: dict) -> str:
        used = {name.split(".")[0] for name in known}
        while (name := f"{letter}-new-{self.new_number()}") in used:
            pass
        return name

    def who(self, text: str) -> dict:
        name, mailbox = person(text)
        known = self.people.get(mailbox.lower())
        return {"emailAddress": {"name": name or (known["name"] if known else mailbox), "address": mailbox}}

    # ------------------------------------------------------------------------------------------------
    # Lists.

    def selected(self, kind: str, select: str | list) -> set[str] | None:
        """The fields to return, or None for all."""
        asked = [name.strip() for part in ([select] if isinstance(select, str) else select) for name in part.split(",") if name.strip()]
        known = {name.casefold(): name for name in SELECTED[kind]}
        if odd := [name for name in asked if name.casefold() not in known]:
            raise bad(f"Could not find a property named '{odd[0]:.60}' here on type 'microsoft.graph.{kind}'. select may name {', '.join(known.values())}")
        return {"id", *(known[name.casefold()] for name in asked)} if asked else None

    def one(self, kind: str, item: dict, select: str | list = "") -> dict:
        fields = self.selected(kind, select)
        return {key: value for key, value in item.items() if fields is None or key in fields}

    def listed(
        self, kind: str, items: list[dict], url: str, size: int, show: Callable | None = None, *,
        top=None, skip=0, search="", filter="", orderby="", select="", count=False, fetchAllPages=False, skiptoken="", **window,
    ) -> dict:
        """A page of ``items``, which a search has already chosen, as a list tool answers. ``show`` makes of one what is given."""
        fields = self.selected(kind, select)
        orderby, select = (value if isinstance(value, str) else ",".join(value) for value in (orderby, select))
        if search and (filter or orderby or skip):
            raise bad(f"search cannot be combined with {'filter' if filter else 'orderby' if orderby else 'skip'}. Use one of them; for the next page, skiptoken")
        if top is not None and not 1 <= top <= 1000:
            raise bad(f"top must be from 1 to 1000, not {top}")
        order = [part.split() for part in orderby.split(",") if part.strip()]
        try:
            test, named = filtering(filter, FILTERS[kind]) if filter else (None, [])
            for name, *way in order:
                if FILTERS[kind].get(name, list) is list or [word.lower() for word in way] not in ([], ["asc"], ["desc"]):
                    known = ", ".join(key for key, value in FILTERS[kind].items() if value is not list)
                    raise ValueError(f"orderby {' '.join([name, *way])!r:.60} is not supported: use one of {known}, then asc or desc")
            if test:
                items = [item for item in items if test(item)]
        except ValueError as error:
            raise bad(error) from None
        if kind == "message" and filter and [name for name, *_ in order] != list(dict.fromkeys(named))[:len(order)]:
            rule = "With filter, the properties in orderby must also be in filter, first and in the same order"
            raise graph("400 Bad Request", "InefficientFilter", f"The restriction or sort order is too complex for this operation. {rule}")
        for name, *way in reversed(order):
            items = sorted(items, key=lambda item: (value.casefold() if isinstance(value := within(item, name), str) else value or ""), reverse=[word.lower() for word in way] == ["desc"])
        if skiptoken:
            path, _, query = skiptoken.strip().partition("?")
            link = {key: value for key, (value, *_) in parse_qs(query).items()}
            place = link.get("$skiptoken", link.get("$skip", ""))
            if not path.endswith(f"/v1.0/{url}") or not re.fullmatch(r"[0-9]{1,9}", place):
                raise bad("skiptoken must be the whole @odata.nextLink of the previous answer of this list")
            for key, value in {**window, "$search": search, "$filter": filter, "$orderby": orderby}.items():
                if link.get(key, "") != value:
                    raise bad(f"The @odata.nextLink is of a list with {key} {link.get(key, '')!r:.200}: give the same {key.lstrip('$')} with it")
            skip = int(place)
        shown = items[skip:] if fetchAllPages else items[skip:][:top or size]
        answer = {"@odata.count": len(items)} if count else {}
        answer["value"] = [{key: value for key, value in (show(item) if show else item).items() if fields is None or key in fields} for item in shown]
        if skip + len(shown) < len(items):
            asked = {**window, "$top": top, "$search": search, "$filter": filter, "$orderby": orderby, "$select": select}
            asked["$skiptoken" if search else "$skip"] = skip + len(shown)
            answer["@odata.nextLink"] = f"https://graph.microsoft.com/v1.0/{url}?{urlencode({key: value for key, value in asked.items() if value}, safe='$,')}"
        return answer

    # ------------------------------------------------------------------------------------------------
    # Mail.

    def message(self, name: str) -> dict:
        if name not in self.messages:
            why = f"no message has the id {name!r:.80}. A list gives each id, and moving a mail changes it"
            raise graph("404 Not Found", "ErrorItemNotFound", f"The specified object was not found in the store: {why}")
        return self.messages[name]

    def text(self, message: dict) -> str:
        said = plain(message["body"]) if message.get("html") else message["body"]
        return "\n\n".join(part for part in (said, message.get("quoted")) if part)

    def mail(self, message: dict) -> dict:
        """A message as Graph gives it."""
        at, text = stamp(moment(message["at"]).replace(tzinfo=self.zone)), self.text(message)
        lists = {f"{key}Recipients": [self.who(who) for who in message.get(key, [])] for key in ("to", "cc", "bcc")}
        return {
            "id": message["id"], "createdDateTime": at, "lastModifiedDateTime": at, "receivedDateTime": at, "sentDateTime": at, "hasAttachments": bool(message.get("attachments")),
            "subject": message["subject"], "bodyPreview": " ".join(text.split())[:255], "importance": message.get("importance", "normal"), "parentFolderId": message["folder"],
            "conversationId": message.get("conversation", message["id"].split(".")[0]), "isRead": not message.get("unread", False), "isDraft": message.get("draft", False),
            "webLink": f"https://outlook.office365.com/owa/?ItemID={message['id']}&exvsurl=1&viewmodel=ReadMessageItem", "categories": message.get("categories", []),
            "body": {"contentType": "text", "content": text}, "sender": self.who(message["from"]), "from": self.who(message["from"]), **lists,
            "replyTo": [self.who(who) for who in message.get("replyTo", [])], "flag": message.get("flag", {"flagStatus": "notFlagged"}),
        }

    def mails(self, url: str, messages: list[dict], options: dict) -> dict:
        messages = [message for _, message in sorted(enumerate(messages), key=lambda pair: (pair[1]["at"], pair[0]), reverse=True)]
        if search := options.get("search"):
            try:
                test, words = searching(search)
            except ValueError as error:
                raise bad(error) from None
            texts = {}
            for message in messages:
                names = {key: [" ".join(self.who(who)["emailAddress"].values()) for who in message.get(key, [])] for key in ("to", "cc", "bcc")}
                texts[message["id"]] = names | {
                    "from": [" ".join(self.who(message["from"])["emailAddress"].values())], "subject": [message["subject"]], "body": [self.text(message)],
                    "attachment": [attached["name"] for attached in message.get("attachments", [])],
                    "hasattachment": bool(message.get("attachments")), "importance": message.get("importance", "normal"), "at": moment(message["at"]).replace(tzinfo=self.zone).astimezone(UTC),
                }
            messages = [message for message in messages if test(texts[message["id"]])]
            if words:
                scores = {message["id"]: hits(" ".join(words), *(text for key in ("from", "subject", "body") for text in texts[message["id"]][key])) for message in messages}
                messages = [message for message in messages if scores[message["id"]] == max(scores.values()) > 0]
        return self.listed("message", [self.mail(message) for message in messages], url, 10, **options)

    def list_mail_messages(self, **options) -> dict:
        return self.mails("me/messages", self.state["messages"], options)

    def folder(self, name: str) -> str:
        found = name if name in self.folders else name.casefold()
        if found not in self.folders:
            known = ", ".join(f"{key} ({value})" for key, value in self.folders.items())
            raise graph("404 Not Found", "ErrorFolderNotFound", f"The specified folder could not be found in the store: {name!r:.80}. The folders' ids are {known}")
        return found

    def list_mail_folder_messages(self, mailFolderId: str, **options) -> dict:
        folder = self.folder(mailFolderId)
        return self.mails(f"me/mailFolders/{folder}/messages", [message for message in self.state["messages"] if message["folder"] == folder], options)

    def list_mail_folders(self) -> dict:
        held = {folder: [message for message in self.state["messages"] if message["folder"] == folder] for folder in self.folders}
        return {"value": [
            {"id": key, "displayName": name, "parentFolderId": "msgfolderroot", "childFolderCount": 0, "isHidden": False,
             "unreadItemCount": sum(message.get("unread", False) for message in held[key]), "totalItemCount": len(held[key])}
            for key, name in sorted(self.folders.items(), key=lambda pair: pair[1].casefold())
        ]}

    def get_mail_message(self, messageId: str, select: str | list = "") -> dict:
        return self.one("message", self.mail(self.message(messageId)), select)

    def list_mail_attachments(self, messageId: str) -> dict:
        message = self.message(messageId)
        return {"value": [{"id": f"{message['id']}.a{at}", "isInline": False, **attached} for at, attached in enumerate(message.get("attachments", []), 1)]}

    def addresses(self, given: list[dict], key: str) -> list[str]:
        """Recipients the agent gave, as the data keeps them."""
        found = {}
        for item in given:
            mailbox, name = item.get("emailAddress", {}).get("address", ""), " ".join(re.sub(r'[<>"]', " ", item.get("emailAddress", {}).get("name", "")).split())
            try:
                text = person(mailbox)[1]
            except ValueError as error:
                raise bad(f"{key}: {error}" if mailbox else f"{key}: each needs emailAddress.address") from None
            found.setdefault(text.lower(), f"{name} <{text}>" if name else text)
        return list(found.values())

    def compose(self, message: dict, given: dict) -> None:
        """Puts into a message what the agent gave in Graph's form."""
        for key in ("to", "cc", "bcc"):
            if f"{key}Recipients" in given:
                message[key] = self.addresses(given[f"{key}Recipients"], f"{key}Recipients")
        for key in ("subject", "categories"):
            if key in given:
                message[key] = given[key]
        if "importance" in given:
            message.pop("importance", None)
            message |= {} if given["importance"] == "normal" else {"importance": given["importance"]}
        if "body" in given:
            if "content" not in given["body"]:
                raise bad("body needs its content, and a blank one counts as left out")
            message.pop("quoted", None)
            message |= {"body": given["body"]["content"], "html": given["body"].get("contentType") == "html"}
        for attached in given.get("attachments", []):
            if not {"name", "contentBytes"} <= set(attached):
                raise bad("an attachment needs its name and contentBytes, the file in base64")
            try:
                content = "".join(attached["contentBytes"].split())
                size = len(base64.b64decode(content, validate=True))
            except ValueError:
                raise bad(f"the contentBytes of the attachment {attached['name']!r:.60} are not base64") from None
            message.setdefault("attachments", []).append({"name": attached["name"], "contentType": attached.get("contentType", "application/octet-stream"), "size": size, "contentBytes": content})

    def draft(self, **fields) -> dict:
        name, sender = self.new_id("m", self.messages), f"{self.state['user']['name']} <{self.state['user']['address']}>"
        made = {"id": name, "folder": "drafts", "at": self.now.isoformat(), "from": sender, "to": [], "subject": "", "body": "", "draft": True}
        return made | fields

    def send(self, message: dict) -> dict:
        """Sends a draft that is not in the state, or no longer."""
        if not any(message.get(key) for key in ("to", "cc", "bcc")):
            raise graph("400 Bad Request", "ErrorInvalidRecipients", "At least one recipient is needed: give toRecipients")
        self.state["messages"].append({key: value for key, value in message.items() if key != "draft"} | {"folder": "sentitems", "at": self.now.isoformat()})
        return {"success": True}

    def create_draft_email(self, body: dict, select: str | list = "") -> dict:
        if not (given := filled(body)):
            raise bad("The draft is empty: give at least a subject, a body or recipients")
        self.compose(message := self.draft(), given)
        shown = self.one("message", self.mail(message), select)
        self.state["messages"].append(message)
        return shown

    def update_mail_message(self, messageId: str, body: dict, select: str | list = "") -> dict:
        message = self.message(messageId)
        given = self.changes(body, self.mail(message), ("toRecipients", "ccRecipients", "bccRecipients", "categories"))
        if not message.get("draft") and (fixed := {"subject", "body", "toRecipients", "ccRecipients", "bccRecipients"} & set(given)):
            raise bad(f"{', '.join(sorted(fixed))} can be changed only on a draft, and this message is none")
        self.compose(message, given)
        if "isRead" in given:
            message.pop("unread", None)
            message |= {} if given["isRead"] else {"unread": True}
        if "flag" in given:
            message.pop("flag", None)
            flag = {"flagStatus": "flagged"} | given["flag"]
            try:
                flag |= {key: given_time(flag[key], key) for key in ("startDateTime", "dueDateTime") if key in flag}
                self.check_flag(flag)
            except ValueError as error:
                raise bad(error) from None
            message |= {} if flag["flagStatus"] == "notFlagged" else {"flag": flag}
        return self.one("message", self.mail(message), select)

    def changes(self, body: dict, now: dict, lists: tuple) -> dict:
        """What an update changes of an item that Graph gives as ``now``: one empty list and nothing else empties it."""
        given = filled(body)
        if not given and len(body) == 1 and next(iter(body)) in lists and next(iter(body.values())) == []:
            return body
        for key in (*lists, "subject", "location", "body"):
            if key in body and key not in given and filled(now["bodyPreview" if key == "body" else key]):
                how = f"to empty it, give {key} [] alone, in an update of its own" if key in lists else "it cannot be emptied here"
                raise bad(f"Nothing was changed: {key} is given blank but holds something. Leave it out to keep it; {how}")
        if not given:
            raise bad("The update changes nothing: give the properties to change. A blank text or list counts as left out, but for a single empty list, which empties it")
        return given

    def send_mail(self, body: dict) -> dict:
        given = filled(body)
        if given.get("SaveToSentItems") is False:
            raise bad("SaveToSentItems false is not supported here: what is sent is always kept in Sent Items")
        self.compose(message := self.draft(), given.get("Message", {}))
        if not message["subject"] and not message["body"] and "attachments" not in message:
            raise bad("The message has neither a subject nor a body: give them in Message")
        return self.send(message)

    def send_draft_message(self, messageId: str) -> dict:
        message = self.message(messageId)
        if not message.get("draft"):
            raise bad("This message is not a draft: it was sent or received already")
        self.state["messages"].remove(message)
        return self.send(message | {"id": self.moved(message)})

    def moved(self, message: dict) -> str:
        """The id a message has once it is in another folder."""
        name, _, times = message["id"].partition(".")
        return f"{name}.{int(times or 0) + 1}"

    def answer(self, original: dict, given: dict, everyone: bool = False, forward: bool = False) -> dict:
        """A draft that answers or forwards a message, with what the agent gave."""
        if original.get("draft"):
            raise bad("This message is a draft, which cannot be answered or forwarded: send it first")
        given, message = filled(given), filled(given).get("Message", {})
        if "Comment" in given and "body" in message:
            raise bad("Give either Comment or the body of Message, not both")
        senders = original.get("replyTo") or [original["from"]]
        to = {} if forward else {address(who): who for who in (*senders, *(original["to"] if everyone else []))}
        cc = {address(who): who for who in original.get("cc", []) if everyone and address(who) not in to}
        if everyone and len(to | cc) > 1:
            to.pop(self.me, None)
            cc.pop(self.me, None)
        sign, subject = "FW" if forward else "RE", original["subject"]
        head = [("From", [original["from"]]), ("To", original["to"]), ("Cc", original.get("cc", []))]
        people = [f"{name}: " + "; ".join("{name} <{address}>".format(**self.who(who)["emailAddress"]) for who in who_all) for name, who_all in head if who_all]
        people.insert(1, f"Sent: {moment(original['at']).replace(tzinfo=self.zone).astimezone(UTC):%A, %B %-d, %Y %H:%M} (UTC)")
        made = self.draft(to=list(to.values()), subject=subject if re.match(rf"{sign}:", subject, re.I) else f"{sign}: {subject}".strip(), body=given.get("Comment", ""), html=True)
        made |= {"quoted": "\n".join(["_" * 32, *people, f"Subject: {subject}", "", self.text(original)]), "conversation": original.get("conversation", original["id"].split(".")[0])}
        made |= {"cc": list(cc.values())} if cc else {}
        made |= {"attachments": copy.deepcopy(original["attachments"])} if forward and "attachments" in original else {}
        if forward:
            if ("ToRecipients" in given) == ("toRecipients" in message):
                raise bad("Give the recipients once: either ToRecipients or the toRecipients of Message")
            made["to"] = self.addresses(given.get("ToRecipients", []), "ToRecipients")
        self.compose(made, message)
        return made

    def reply_mail_message(self, messageId: str, body: dict) -> dict:
        return self.send(self.answer(self.message(messageId), body))

    def reply_all_mail_message(self, messageId: str, body: dict) -> dict:
        return self.send(self.answer(self.message(messageId), body, everyone=True))

    def forward_mail_message(self, messageId: str, body: dict) -> dict:
        return self.send(self.answer(self.message(messageId), body, forward=True))

    def create_reply_draft(self, messageId: str, body: dict, select: str | list = "") -> dict:
        message = self.answer(self.message(messageId), body)
        shown = self.one("message", self.mail(message), select)
        self.state["messages"].append(message)
        return shown

    def move(self, message: dict, folder: str) -> dict:
        if message["folder"] != folder:
            if folder == "drafts" and not message.get("draft") or message.get("draft") and folder not in ("drafts", "deleteditems"):
                raise bad("Drafts holds only drafts, and a draft can be only there or in Deleted Items")
            message |= {"id": self.moved(message), "folder": folder}
        return self.mail(message)

    def move_mail_message(self, messageId: str, body: dict) -> dict:
        message = self.message(messageId)
        if "DestinationId" not in (given := filled(body)):
            raise bad("DestinationId is required: a folder's id")
        return self.move(message, self.folder(given["DestinationId"]))

    def delete_mail_message(self, messageId: str) -> dict:
        return self.move(self.message(messageId), "deleteditems")

    # ------------------------------------------------------------------------------------------------
    # Calendar. An occurrence of a series is worked out as an event of its own, with its ``day``.

    def occurrence(self, series: dict, day: str) -> dict | None:
        """The occurrence a series has on ``day``, or None when it is deleted."""
        change = series.get("changes", {}).get(day, {})
        if change is None:
            return None
        moves = date.fromisoformat(day) - clock(series["start"]).date()
        times = {key: series[key] | {"dateTime": (clock(series[key]) + moves).isoformat()} for key in ("start", "end")}
        return {key: value for key, value in series.items() if key not in ("recurrence", "changes")} | times | change | {"id": f"{series['id']}.{day.replace('-', '')}", "day": day}

    def event(self, name: str) -> dict:
        """An event, a series or an occurrence, by its id."""
        series, _, day = name.partition(".")
        found = self.events.get(series)
        if found and day:
            iso = f"{day[:4]}-{day[4:6]}-{day[6:]}"
            fits = "recurrence" in found and re.fullmatch(r"(19|20|21)\d\d(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])", day)
            try:
                found = self.occurrence(found, iso) if fits and iso in {at.isoformat() for at in dates(found["recurrence"], date.fromisoformat(iso))} else None
            except ValueError:
                found = None
        if not found:
            raise graph("404 Not Found", "ErrorItemNotFound", f"The specified object was not found in the store: no event has the id {name!r:.80}. get-calendar-view gives each id")
        return found

    def span(self, event: dict) -> tuple[datetime, datetime]:
        """When an event is; an all-day one from midnight to midnight where the mailbox is."""
        if event.get("allDay"):
            return tuple(clock(event[key]).replace(tzinfo=self.zone).astimezone(UTC) for key in ("start", "end"))
        return utc(event["start"]), utc(event["end"])

    def between(self, begins: datetime, ends: datetime) -> list[dict]:
        """The events, and the occurrences of series, that are at least in part between two instants, by their start."""
        found = []
        for event in self.state["events"]:
            if "recurrence" not in event:
                found.append(event)
                continue
            length, changes = clock(event["end"]) - clock(event["start"]) + 2 * DAY, event.get("changes", {})
            days = {day.isoformat() for day in dates(event["recurrence"], (ends + 2 * DAY).date()) if day >= (begins - length).date()} | set(changes)
            found += filter(None, (self.occurrence(event, day) for day in days))
        spans = [(*self.span(event), event) for event in found]
        return [event for start, end, event in sorted(spans, key=lambda item: (item[0], item[1], item[2]["id"])) if start < ends and (end > begins or start == end >= begins)]

    def response(self, event: dict) -> str:
        """The person's own answer."""
        if "organizer" not in event:
            return "organizer"
        answers = {address(guest["address"]): guest.get("response", "notResponded") for guest in event["attendees"]}
        return "notResponded" if answers[self.me] == "none" else answers[self.me]

    def shown_as(self, event: dict) -> str:
        by_answer = {"organizer": "busy", "accepted": "busy", "declined": "free"}.get(self.response(event), "tentative")
        return "free" if event.get("cancelled") else event.get("showAs") or by_answer

    def seen(self, event: dict, place: str = "UTC") -> dict:
        """An event as Graph gives it, its times in the zone ``place``."""
        text, organizer = plain(event["body"]) if event.get("html") else event.get("body", ""), event.get("organizer", f"{self.state['user']['name']} <{self.me}>")

        def when(key: str) -> dict:
            at = clock(event[key]) if event.get("allDay") else utc(event[key]).astimezone(zone(place))
            return {"dateTime": f"{at:%Y-%m-%dT%H:%M:%S}.0000000", "timeZone": place}

        series, day = self.events.get(event["id"].partition(".")[0]), event.get("day")
        kind = "seriesMaster" if "recurrence" in event else "singleInstance" if day is None else "exception" if series.get("changes", {}).get(day) else "occurrence"
        link = event.get("onlineMeeting")
        shown = {
            "id": event["id"], "subject": event["subject"], "bodyPreview": " ".join(text.split())[:255], "body": {"contentType": "text", "content": text}, "start": when("start"), "end": when("end"),
            "originalStartTimeZone": event["start"]["timeZone"], "originalEndTimeZone": event["end"]["timeZone"], "isAllDay": event.get("allDay", False),
            "location": {"displayName": event.get("location", "")},
            "organizer": self.who(organizer), "isOrganizer": "organizer" not in event,
            "attendees": [{"type": guest.get("type", "required"), "status": {"response": guest.get("response", "none")}, **self.who(guest["address"])} for guest in event.get("attendees", [])],
            "responseStatus": {"response": self.response(event)}, "showAs": self.shown_as(event), "sensitivity": event.get("sensitivity", "normal"), "importance": event.get("importance", "normal"),
            "categories": event.get("categories", []), "isReminderOn": event.get("reminder") is not None, "reminderMinutesBeforeStart": event.get("reminder") or 0,
            "isCancelled": event.get("cancelled", False),
            "isOnlineMeeting": link is not None, "onlineMeeting": {"joinUrl": link} if link else None, "allowNewTimeProposals": not event.get("noProposals", False),
            "webLink": f"https://outlook.office365.com/calendar/item/{event['id']}", "type": kind, "seriesMasterId": series["id"] if day else None, "recurrence": None,
        }
        if "recurrence" in event:
            span = event["recurrence"]["range"] | {"recurrenceTimeZone": event["start"]["timeZone"]}
            shown["recurrence"] = event["recurrence"] | {"range": span}
        if day:
            shown["originalStart"] = stamp(utc(self.occurrence({key: value for key, value in series.items() if key != "changes"}, day)["start"]))
        return shown

    def agenda(self, url: str, events: list[dict], timezone: str, options: dict) -> dict:
        """A list of events: chosen and ordered by their times in UTC, given in ``timezone``."""
        known = {event["id"]: event for event in events}
        return self.listed("event", [self.seen(event) for event in events], url, 10, lambda item: self.seen(known[item["id"]], timezone), **options)

    def place(self, timezone: str) -> str:
        try:
            zone(timezone)
        except ValueError as error:
            raise bad(error) from None
        return timezone

    def list_calendar_events(self, timezone: str = "UTC", **options) -> dict:
        return self.agenda("me/events", sorted(self.state["events"], key=lambda event: self.span(event)[0]), self.place(timezone), options)

    def get_calendar_view(self, startDateTime: str, endDateTime: str, timezone: str = "UTC", **options) -> dict:
        try:
            begins, ends = instant(startDateTime), instant(endDateTime)
        except ValueError as error:
            raise bad(error) from None
        if not timedelta() < ends - begins <= 1825 * DAY:
            raise bad("endDateTime must be after startDateTime, and at most 1825 days after it")
        return self.agenda("me/calendarView", self.between(begins, ends), self.place(timezone), {**options, "startDateTime": startDateTime, "endDateTime": endDateTime})

    def get_calendar_event(self, eventId: str, select: str | list = "", timezone: str = "UTC") -> dict:
        return self.one("event", self.seen(self.event(eventId), self.place(timezone)), select)

    def guests(self, given: list[dict], before: list[dict]) -> list[dict]:
        """The attendees the agent gave, without the organizer, keeping what is known of those there ``before``."""
        known, kinds, found = {address(guest["address"]): guest for guest in before}, {}, self.addresses(given, "attendees")
        for item in given:
            if "type" in item:
                kinds[address(item["emailAddress"]["address"])] = {"type": item["type"]}
        return [known.get(address(who), {"address": who}) | kinds.get(address(who), {}) for who in found if address(who) != self.me]

    def fields(self, given: dict, event: dict) -> dict:
        """What the agent gave of an event, as the data keeps it; ``event`` is as it was."""
        made = {key: given[key] for key in ("subject", "showAs", "sensitivity", "importance", "categories") if key in given}
        made |= {key: given_time(given[key], key) for key in ("start", "end") if key in given}
        if "isAllDay" in given:
            made["allDay"] = given["isAllDay"]
        for key in ("start", "end"):  # A time given as it was, in whatever zone, is no change.
            if key in made and key in event:
                if made.get("allDay", event.get("allDay")) and event.get("allDay"):
                    made[key]["timeZone"] = event[key]["timeZone"]
                elif not event.get("allDay") and utc(made[key]) == utc(event[key]):
                    made[key] = event[key]
        if "body" in given:
            if "content" not in given["body"]:
                raise ValueError("body needs its content, and a blank one counts as left out")
            made |= {"body": given["body"]["content"], "html": given["body"].get("contentType") == "html"}
        if "location" in given:
            made["location"] = given["location"]["displayName"]
        if "attendees" in given:
            made["attendees"] = self.guests(given["attendees"], event.get("attendees", []))
        if given.get("isReminderOn") is False:
            if "reminderMinutesBeforeStart" in given:
                raise ValueError("reminderMinutesBeforeStart goes with isReminderOn true")
            made["reminder"] = None
        elif "isReminderOn" in given or "reminderMinutesBeforeStart" in given:
            old = event.get("reminder")
            made["reminder"] = given.get("reminderMinutesBeforeStart", 15 if old is None else old)
            if made["reminder"] != int(made["reminder"]) or made["reminder"] < 0:
                raise ValueError("reminderMinutesBeforeStart must be a whole number, 0 or more")
            made["reminder"] = int(made["reminder"])
        if given.get("isOnlineMeeting") and "onlineMeeting" not in event:
            made["onlineMeeting"] = f"https://teams.microsoft.com/l/meetup-join/{event['id'].replace('.', '-')}"
        elif given.get("isOnlineMeeting") is False and "onlineMeeting" in event:
            raise ValueError("Once a meeting is online, isOnlineMeeting cannot be changed again")
        if "allowNewTimeProposals" in given:
            made["noProposals"] = not given["allowNewTimeProposals"]
        merged = event | made
        if "recurrence" in merged | given and merged["end"]["timeZone"] != merged["start"]["timeZone"]:
            place = merged["start"]["timeZone"]
            made["end"] = {"dateTime": utc(merged["end"]).astimezone(zone(place)).replace(tzinfo=None).isoformat(), "timeZone": place}
            merged |= made
        if "recurrence" in given:
            place = given["recurrence"].get("range", {}).pop("recurrenceTimeZone", merged["start"]["timeZone"])
            if zone(place) != zone(merged["start"]["timeZone"]):
                raise ValueError(f"recurrenceTimeZone {place} must be the zone of the event's start, {merged['start']['timeZone']}")
            made["recurrence"] = repeated(given["recurrence"], clock(merged["start"]).date())
            first = next(dates(made["recurrence"], clock(merged["start"]).date() + 366 * 5 * DAY), None)
            if first is None:
                raise ValueError("The recurrence has no occurrence in the first 5 years of its range")
            moves = first - clock(merged["start"]).date()
            made |= {key: merged[key] | {"dateTime": (clock(merged[key]) + moves).isoformat()} for key in ("start", "end")}
            made["recurrence"]["range"]["startDate"] = first.isoformat()
        return made

    def notify(self, event: dict, kind: str, to: list[str], **more) -> None:
        if to:
            self.state["notices"].append({"event": event["id"], "kind": kind, "to": to, **{key: value for key, value in more.items() if value}})

    def create_calendar_event(self, body: dict) -> dict:
        given = filled(body)
        event = {"id": self.new_id("e", self.events), "subject": ""}
        try:
            if lacks := [key for key in ("start", "end") if key not in given]:
                raise ValueError(f"{' and '.join(lacks)} must be given, as {{dateTime, timeZone}}")
            event |= self.fields({"isReminderOn": True} | given, event)
            event = {key: value for key, value in event.items() if value is not None}
            self.check_event(event)
        except ValueError as error:
            raise bad(error) from None
        self.state["events"].append(event)
        self.notify(event, "invitation", [guest["address"] for guest in event.get("attendees", [])])
        self.events[event["id"]] = event
        return self.seen(event)

    def retimed(self, event: dict, made: dict) -> bool:
        """Whether a change is of when an event is, and not only of how long its series goes on."""
        pattern = "recurrence" in made and made["recurrence"]["pattern"] != event.get("recurrence", {}).get("pattern")
        return bool({"start", "end", "allDay"} & set(made)) or pattern

    def change(self, event: dict, made: dict | None) -> dict | None:
        """Changes an event, a series or an occurrence, or with None deletes it; gives it as it is then."""
        series = self.events[event["id"].partition(".")[0]]
        if "day" in event:
            old = series.setdefault("changes", {}).get(event["day"], {})
            series["changes"][event["day"]] = None if made is None else old | made
            return self.occurrence(series, event["day"])
        if made is None:
            self.state["events"].remove(series)
            return None
        changes = series.pop("changes", {})
        if self.retimed(series, made):
            changes = {}
        if "attendees" in made:
            old, new = ({address(guest["address"]): guest for guest in guests} for guests in (series.get("attendees", []), made["attendees"]))
            for change in changes.values():
                if change and "attendees" in change:
                    kept = [guest for guest in change["attendees"] if address(guest["address"]) in new or address(guest["address"]) not in old]
                    there = {address(guest["address"]) for guest in kept}
                    change["attendees"] = kept + [guest for who, guest in new.items() if who not in old and who not in there]
        series |= made
        if "recurrence" in made and changes:
            days = {day.isoformat() for day in dates(series["recurrence"], date.fromisoformat(max(changes)))}
            changes = {day: change for day, change in changes.items() if day in days}
        if changes:
            series["changes"] = changes
        for key in [key for key, value in series.items() if value is None]:
            del series[key]
        return series

    def update_calendar_event(self, eventId: str, body: dict) -> dict:
        event = self.event(eventId)
        given = self.changes(body, self.seen(event), ("attendees", "categories"))
        before = [guest["address"] for guest in event.get("attendees", [])]
        try:
            made = {key: value for key, value in self.fields(given, event).items() if event.get(key) != value}
            if "organizer" in event and (others := set(made) - OWN):
                raise ValueError(f"Only the organizer, {event['organizer']}, can change {', '.join(sorted(others))}. An attendee can change showAs, reminder, importance, sensitivity and categories")
            if "day" in event and "recurrence" in made:
                raise ValueError(f"An occurrence has no recurrence of its own: that of the series is changed with its id, {eventId.partition('.')[0]}")
            if "recurrence" in event and "start" in made and "recurrence" not in given and clock(made["start"]).date() != clock(event["start"]).date():
                raise ValueError("To move a series to another day, give its recurrence too, with the new startDate")
            if self.retimed(event, made) and "attendees" in event | made:
                made["attendees"] = [{key: value for key, value in guest.items() if key != "response"} for guest in (event | made)["attendees"]]
            event = self.change(event, made)
            self.check_event(self.events[event["id"].partition(".")[0]])
        except ValueError as error:
            raise bad(error) from None
        after = [guest["address"] for guest in event.get("attendees", [])]
        if "organizer" not in event:
            self.notify(event, "cancellation", [who for who in before if who not in after])
            self.notify(event, "invitation", [who for who in after if who not in before])
            if set(made) - OWN - {"attendees"}:
                self.notify(event, "update", [who for who in after if who in before])
        return self.seen(event)

    def cancel(self, event: dict, comment: str = "") -> dict:
        if "organizer" not in event and not event.get("cancelled"):
            self.notify(event, "cancellation", [guest["address"] for guest in event.get("attendees", [])], comment=comment)
        self.change(event, None)
        return {"success": True}

    def delete_calendar_event(self, eventId: str) -> dict:
        return self.cancel(self.event(eventId))

    def cancel_calendar_event(self, eventId: str, body: dict) -> dict:
        event = self.event(eventId)
        if "organizer" in event:
            raise bad("Your request can't be completed. You need to be an organizer to cancel a meeting.")
        return self.cancel(event, filled(body).get("Comment", ""))

    def respond(self, name: str, answer: str, body: dict) -> dict:
        event, given = self.event(name), filled(body)
        if "organizer" not in event:
            raise bad("This event is the person's own: only an invitation from someone else can be answered")
        if event.get("cancelled"):
            raise bad("The organizer has cancelled this meeting, so it cannot be answered")
        proposed, sent = given.get("ProposedNewTime"), given.get("SendResponse", True)
        if not sent and ("Comment" in given or proposed):
            raise bad("With SendResponse false nothing is sent to the organizer, so there can be no Comment and no ProposedNewTime")
        if proposed:
            if event.get("noProposals"):
                raise bad("The organizer does not allow new times to be proposed for this meeting (allowNewTimeProposals is false)")
            try:
                if set(proposed) != {"start", "end"}:
                    raise ValueError("ProposedNewTime needs a start and an end")
                proposed = {key: given_time(proposed[key], key) for key in ("start", "end")}
                self.check_times(proposed)
            except ValueError as error:
                raise bad(error) from None
        made = {"attendees": [guest | {"response": answer} if address(guest["address"]) == self.me else guest for guest in event["attendees"]]}
        self.change(event, made | ({"showAs": None} if "showAs" in event else {}))
        if sent:
            self.notify(event, answer, [event["organizer"]], comment=given.get("Comment"), proposed=proposed)
        return {"success": True}

    def accept_calendar_event(self, eventId: str, body: dict) -> dict:
        return self.respond(eventId, "accepted", body)

    def decline_calendar_event(self, eventId: str, body: dict) -> dict:
        return self.respond(eventId, "declined", body)

    def tentatively_accept_calendar_event(self, eventId: str, body: dict) -> dict:
        return self.respond(eventId, "tentativelyAccepted", body)

    def get_schedule(self, body: dict, timezone: str = "UTC") -> dict:
        given, place = filled(body), self.place(timezone)
        if lacks := {"Schedules", "StartTime", "EndTime"} - set(given):
            raise bad(f"{', '.join(sorted(lacks))} must be given")
        try:
            begins, ends = (utc(given_time(given[key], key)) for key in ("StartTime", "EndTime"))
        except ValueError as error:
            raise bad(error) from None
        minutes = given.get("AvailabilityViewInterval", 30)
        if not 5 <= minutes <= 1440 or minutes != int(minutes):
            raise bad(f"AvailabilityViewInterval must be a whole number of minutes from 5 to 1440, not {minutes}")
        if not timedelta() < ends - begins <= 62 * DAY:
            raise bad("EndTime must be after StartTime, and at most 62 days after it")
        meetings = self.between(begins, ends)
        return {"value": [self.schedule(who, meetings, begins, ends, timedelta(minutes=int(minutes)), place) for who in given["Schedules"]]}

    def schedule(self, asked: str, meetings: list[dict], begins: datetime, ends: datetime, step: timedelta, place: str) -> dict:
        """One person's free and busy times."""
        who = asked.strip().lower()
        if who not in self.people:
            why = f"{asked!r:.80} is not the address of anyone in the directory, so their times are not known. list-users gives addresses"
            return {"scheduleId": asked, "availabilityView": "", "error": {"message": why, "responseCode": "ErrorMailRecipientNotFound"}}
        known, items = self.people[who], []
        for busy in known.get("busy", []):
            items.append((utc(busy["start"]), utc(busy["end"]), busy.get("status", "busy"), busy.get("subject"), busy.get("location"), busy.get("private", False)))
        for event in meetings:
            answer = {address(guest["address"]): guest.get("response", "none") for guest in event.get("attendees", [])} | {address(event.get("organizer", self.me)): "organizer"}
            if event.get("cancelled") or answer.get(who, "declined") == "declined":
                continue
            shown_as = {"organizer": "busy", "accepted": self.shown_as(event)}.get(answer[who], "tentative")
            status = self.shown_as(event) if who == self.me else shown_as
            items.append((*self.span(event), status, event["subject"], event.get("location"), event.get("sensitivity") == "private"))
        items = sorted((item for item in items if item[0] < ends and item[1] > begins), key=lambda item: item[:2])
        view, at = "", begins
        while at < ends:
            view += str(max((SLOT[item[2]] for item in items if item[0] < min(at + step, ends) and item[1] > at), default=0))
            at += step
        shown = [
            {"isPrivate": private, "status": status, **({} if private or not subject else {"subject": subject}), **({} if private or not location else {"location": location}),
             **{key: {"dateTime": f"{when.astimezone(zone(place)):%Y-%m-%dT%H:%M:%S}.0000000", "timeZone": place} for key, when in (("start", start), ("end", end))}}
            for start, end, status, subject, location, private in items
        ]
        return {"scheduleId": asked, "availabilityView": view, "scheduleItems": shown} | self.hours(known)

    # ------------------------------------------------------------------------------------------------
    # The person and their colleagues.

    def hours(self, known: dict) -> dict:
        if not (hours := known.get("workingHours")):
            return {}
        times = {key: f"{hours[key]}:00.0000000" for key in ("startTime", "endTime")}
        return {"workingHours": {"daysOfWeek": hours["daysOfWeek"], **times, "timeZone": {"name": self.state["user"]["timeZone"]}}}

    def user(self, known: dict) -> dict:
        work = {key: known.get(key) for key in ("jobTitle", "department", "officeLocation", "mobilePhone")}
        return {"id": known["address"].lower(), "displayName": known["name"], "mail": known["address"], "userPrincipalName": known["address"], **work}

    def get_mailbox_settings(self) -> dict:
        return {"timeZone": self.state["user"]["timeZone"], "userPurpose": {"value": "user"}, **self.hours(self.state["user"])}

    def get_current_user(self) -> dict:
        return self.user(self.state["user"])

    def list_users(self, ConsistencyLevel: str = "", **options) -> dict:
        found = sorted(map(self.user, self.people.values()), key=lambda user: user["displayName"].casefold())
        if search := options.get("search"):
            if len(search) > LONGEST:
                raise bad(f"The search is longer than {LONGEST} characters: look for a name")
            words = " ".join(re.sub(r'(?i)"|\b(?:displayName|mail|userPrincipalName|jobTitle|department|givenName|surname|description):', " ", re.sub(r"\b(?:OR|AND)\b", " ", search)).split())
            texts = {user["id"]: [user[key] or "" for key in SELECTED["user"][1:]] for user in found}
            scores = {name: hits(words, *held, start=True) for name, held in texts.items()}
            if not terms(words):
                raise bad("The search holds no word: use \"displayName:name\"")
            found = [user for user in found if scores[user["id"]] == max(scores.values()) > 0]
            found.sort(key=lambda user: -hits(words, *texts[user["id"]]))  # Whole words before beginnings.
        return self.listed("user", found, "users", 100, **options)
