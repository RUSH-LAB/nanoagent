"""Todoist, through Doist's own connector.

The tools, what they return and their errors are those of https://github.com/Doist/todoist-ai (now todoist/todoist-mcp),
@todoist/mcp 26.4.0, commit 66f6313 (src/tools/, src/utils/, src/tool-execution-error.ts; MIT, see LICENSE). Nothing lists its
tools without an account, so connector.json, 21 of its 55, was made from the zod schemas in that source. It leaves out what is
not here: workspaces, folders, templates, icons, isUncompletable, a label's order and * in names, as arguments, answers and in
the descriptions, and lines of the instructions. An argument left out is refused by name.

What Todoist itself does follows these, read on 2026-12-25:

  * https://developer.todoist.com/api/v1/: completing a task completes its subtasks, but a recurring one goes to its next date
    and leaves them; reopening one reopens those above it; what is moved or reopened is last in its place; deleting takes all
    inside, and a label off its tasks; archiving a project archives those in it, unarchiving brings back that one alone;
  * https://www.todoist.com/help/articles/introduction-to-dates-and-time-q7VobO: dates in words;
  * .../introduction-to-recurring-dates-YUYVJJAV: ``every`` counts from the task's date, ``every!`` from the day it is completed.
    A new date or time for one occurrence is for that one only: fixed days go on as before, ``every 3 days`` from the new date;
  * .../introduction-to-filters-V98wIH: filters. ``due`` is the deadline of a task without a date;
  * .../usage-limits-in-todoist-e5rcSY and .../use-sub-tasks-in-todoist-kMamDo: LIMITS and the lines after it.

Due dates understood, some of Todoist's own forms being refused (every hour, 14 jan and 14 apr, 3rd friday jan, later this week):
today, tonight, tomorrow, yesterday, (on, this, next) friday, (this, next) weekend, next week, month or year, end of month, mid
January, in 5 days, weeks, months, years, hours or minutes, 27th, Jan 27, Fri Jan 1, 2027-01-27, 01/27/2027; with at 10, 3pm,
15:00, noon, morning, evening, night. Recurring: every (other, 3) day, week, month, year; weekdays, workday, weekend; every 2
weeks on friday; days of the month; last day; 3rd or last friday; each maybe with a time, starting and ending.

Where neither settles anything, the choice made here is this:

  * now is the start of the run's date in the user's time zone, and the week starts on Monday;
  * a weekday said on that day is a week later, but ``every friday`` starts today; every weekend is Saturday; every 2 weeks on
    friday is every other friday, counted from its first date; a month without the day has its last one, from which ``every
    month`` then goes on; 01/02/2027 is refused, as which is the month depends on a setting;
  * a time that a recurring date's words lack, in the data too, is gone when the task is completed; one past its end is refused;
    a task of every friday moved to the day before, and completed then, is due on that friday again;
  * ``7 days`` in a filter is today and six more; an unknown project, section or person in one is refused, not answered empty;
  * a search needs all its words, or beginnings of them, in the task or its description (apps.has), in a project too, where the
    connector looks for the text as it stands; lists keep the data's order, completed tasks the latest first;
  * an archived project's tasks are found only among the completed ones; archiving or deleting a shared one does so for all;
  * a task moved to a project its assignee is not in has none; two labels cannot share a name, whatever its case;
  * colours, goals (5 and 25), ids, cursors, and the wording of refusals that only Todoist's servers know.

The data file is DATA: ``user`` is the account, ``people`` everyone else; ids are 16 letters and digits, a person's digits; times
are UTC and not after now; lists are in the order shown. One project is the ``inbox``; a shared one has ``members``, the user
among them. A task's ``due`` is a day or a day and time in the user's zone, with the words of a recurring date, ``until`` its last
day when they have an end, and ``counts_from``, the usual day, when one of every other friday was moved. ``duration`` is as shown
(1h30m, 3d); ``occurrences`` are the times a recurring task was completed and went on. What calls leave loads again.
"""

import base64
import calendar
import hashlib
import json
import re
import unicodedata
from datetime import UTC, date, datetime, timedelta
from functools import wraps
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import apps

LIMITS = {"content": 500, "description": 16383, "project": 120, "section": 2048, "label": 128, "comment": 15000}
TASKS, SECTIONS, LABELS, LEVELS = 300, 20, 500, 4
PROJECTS = {"free": 5, "pro": 300, "business": 300}
PLANS = {"free": "Todoist Free", "pro": "Todoist Pro", "business": "Todoist Business"}
COLORS = "berry_red red orange yellow olive_green lime_green green mint_green teal sky_blue light_blue blue grape violet lavender magenta salmon charcoal grey taupe".split()
VIEWS = ["list", "board", "calendar", "table"]
STAMP = "%Y-%m-%dT%H:%M:%SZ"


def data_schema() -> dict:
    text, flag, stamp = {"type": "string", "pattern": r"\S"}, {"type": "boolean"}, {"type": "string", "pattern": r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$"}
    key, person, day = {"type": "string", "pattern": "^[A-Za-z0-9]{16}$"}, {"type": "string", "pattern": "^[0-9]+$"}, {"type": "string", "pattern": r"^\d{4}-\d\d-\d\d$"}
    due = {"type": "string", "pattern": r"^\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\d)?$"}
    whole, color = {"type": "integer", "minimum": 0}, {"enum": COLORS}

    def record(required: dict, **optional: dict) -> dict:
        return {"type": "object", "properties": required | optional, "required": list(required), "additionalProperties": False}

    def listed(item: dict) -> dict:
        return {"type": "array", "items": item}

    def sized(kind: str) -> dict:
        return {"type": "string", "minLength": 1, "maxLength": LIMITS[kind]} | ({} if kind == "description" else {"pattern": r"\S"})

    return record(
        {
            "user": record({"id": person, "name": text, "email": text, "timezone": text, "plan": {"enum": list(PLANS)}}, daily_goal=whole, weekly_goal=whole),
            "projects": listed(record(
                {"id": key, "name": sized("project")}, inbox={"const": True}, description=sized("description"), color=color, favorite=flag,
                view={"enum": VIEWS}, parent=key, members=listed(person), archived=flag,
            )),
        },
        people=listed(record({"id": person, "name": text, "email": text})),
        sections=listed(record({"id": key, "project": key, "name": sized("section")}, description=sized("description"))),
        labels=listed(record({"id": key, "name": sized("label")}, color=color, favorite=flag)),
        tasks=listed(record(
            {"id": key, "content": sized("content"), "project": key, "added": stamp}, description=sized("description"), section=key, parent=key,
            priority={"enum": ["p1", "p2", "p3", "p4"]}, labels=listed(sized("label")), due=record({"date": due}, recurring=text, until=day, counts_from=day), deadline=day,
            duration=text, assignee=person, assigned_by=person, added_by=person, completed=stamp,
        )),
        comments=listed(record({"id": key, "content": sized("comment"), "posted": stamp, "by": person}, task=key, project=key, notified=listed(person))),
        occurrences=listed(record({"task": key, "due": due, "recurring": text, "completed": stamp})),
    )


DATA = data_schema()

# ----------------------------------------------------------------------------------------------------
# Failures, as src/tool-execution-error.ts words them, its hints shortened.

DUE_HELP = (
    'A due string must name one specific date or recurrence, such as "tomorrow", "Friday at 3pm", "2026-12-01" or "every weekday"; '
    'a period such as "this week" is not a date.'
)
HINTS = {
    "PREMIUM_ONLY": "The user's Todoist plan does not include a feature this item used: retry without `deadlineDate` and `duration`, and tell the user what was left out.",
    "INVALID_DATE": f"{DUE_HELP} Where a field asks for YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS, send exactly that. Change only the date and retry.",
    "MAX_ITEMS_LIMIT_REACHED": "This project has reached the maximum number of active tasks per project. Complete, delete, or move existing tasks out of it, or use another.",
    "INVALID_SEARCH_QUERY": "Join conditions with & (and), | (or) and ! (not), never the words AND, OR or NOT, and close every parenthesis. Name a project with # and a "
    'label with @, as in "#Inbox" or "@urgent". A filter finds active tasks only: use find-completed-tasks for finished tasks. Not available here: ##, {date}, "created", '
    '"added by", "assigned by", "uncompletable", and dates with a time.',
}
NEXT = {404: "Confirm the referenced IDs exist and are accessible, then retry.", 400: "Check parameter values and formats, then retry."}


class Fail(Exception):
    """A failure of the connector itself (no ``status``), or one Todoist's API answers with. ``whole``: never cut short."""

    def __init__(self, message: str, status: int = 0, code: int = 0, tag: str = "", whole: bool = False) -> None:
        message = " ".join(message.split())
        super().__init__(message if whole or len(message) <= 220 else message[:217] + "...")
        self.tag, self.status = tag, status
        self.context = f"HTTP {status}, code {code}, tag {tag}"

    def alone(self) -> str:
        """As the answer to a whole call."""
        return f"Todoist API request failed ({self.context}).\nMessage: {self}\nTry next: {HINTS.get(self.tag) or NEXT[self.status]}" if self.status else str(self)

    def listed(self) -> str:
        """As one of a batch's failures."""
        return f"{self} ({self.context})" + (f". {HINTS[self.tag]}" if self.tag in HINTS else "") if self.status else str(self)


def missing(what: str = "Not found") -> Fail:
    return Fail(what, 404, 478, "NOT_FOUND")


def invalid(message: str = "Invalid argument value") -> Fail:
    return Fail(message, 400, 20, "INVALID_ARGUMENT_VALUE")


def bad_date() -> Fail:
    return Fail("Date is invalid", 400, 480, "INVALID_DATE")


def bad_query(raw: str = "") -> Fail:
    return Fail(f"Invalid query {raw}" if raw else "The search query is incorrect", 400, 55, "INVALID_SEARCH_QUERY")


def tool(function):
    """A tool: its Fail is the connector's error, and its answer holds no null and no empty object."""

    @wraps(function)
    def call(self, **arguments):
        try:
            return clean(function(self, **arguments))
        except Fail as failure:
            raise apps.ToolError(failure.alone()) from failure

    return call


def clean(value):
    if isinstance(value, dict):
        return {key: kept for key, item in value.items() if (kept := clean(item)) is not None and kept != {}}
    return [clean(item) for item in value] if isinstance(value, list) else value


# ----------------------------------------------------------------------------------------------------
# Texts.


def fold(text: str) -> str:
    """A text without case and accents."""
    return "".join(char for char in unicodedata.normalize("NFD", text) if not unicodedata.combining(char)).casefold()


def quote(text: str) -> str:
    return '"' + text.replace('"', "'") + '"'


def unstarred(name: str) -> str:
    """What a search for a name compares, whose * would be any text."""
    if re.search(r"(?<!\\)\*", name):
        raise Fail("* in names is not available here: give the name, or a part of it where a name is searched for.")
    return fold(name.replace("\\*", "*"))


def duration(prefix: str, text: str) -> str:
    """A duration in its one short form: 90m is 1h30m."""
    found = re.fullmatch(r"(?:(\d{1,4}(?:\.\d{1,4})?)h)?(?:(\d{1,5})m)?|(\d{1,4})d", "".join(text.lower().split()), re.ASCII)
    days, minutes = (int(found[3] or 0), int(float(found[1] or 0) * 60 + int(found[2] or 0) + 0.5)) if found else (0, 0)
    if not days and not 0 < minutes < 600000:
        raise Fail(f'{prefix}: Invalid duration format "{text}": Use format like "2h", "30m", "2h30m", "1.5h", or "3d"')
    return f"{days}d" if days else (f"{minutes // 60}h" if minutes >= 60 else "") + (f"{minutes % 60}m" if minutes % 60 else "")


# ----------------------------------------------------------------------------------------------------
# Dates in words, and what recurs.

WEEKDAYS = {name: index for index, names in enumerate(("monday mon", "tuesday tue tues", "wednesday wed", "thursday thu thur thurs", "friday fri", "saturday sat", "sunday sun")) for name in names.split()}
MONTHS = {name: index for index in range(1, 13) for name in (calendar.month_name[index].lower(), calendar.month_abbr[index].lower())} | {"sept": 9}
HOURS = {"morning": 9, "noon": 12, "afternoon": 12, "evening": 19, "night": 22}
TIME = re.compile(
    r"(?:\bat |@ ?)?(?<![\d:])(?P<h12>\d{1,2})(?::(?P<m12>\d\d))? ?(?P<half>am|pm)\b|(?:\bat |@ ?)?(?<![\d:])(?P<h24>\d{1,2}):(?P<m24>\d\d)(?![\d:])"
    rf"|\bat (?P<hour>\d{{1,2}})(?![\d:])|(?:\b(?:in the|at) )?\b(?P<part>{'|'.join(HOURS)})\b", re.ASCII,
)
UNITS = {"day": ("day", 1), "week": ("day", 7), "month": ("month", 1), "year": ("month", 12)}
ADVERBS = {"daily": "every day", "weekly": "every week", "monthly": "every month", "yearly": "every year", "everyday": "every day"}
NUMBERS = {"a": 1, "an": 1} | {word: number for number, word in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)}
NTH = r"(\d{1,2})(?:st|nd|rd|th)"


def spelled(text: str) -> str:
    """A text in small letters, its short ways written out: ``every two weeks``, ``everyday``, ``every morning``, ``tonight``."""
    text = " ".join(text.lower().split())
    text = re.sub(rf"\b({'|'.join(NUMBERS)}) (?=(?:minute|hour|day|week|month|year)s?\b)", lambda found: f"{NUMBERS[found[1]]} ", text)
    text = re.sub(rf"^({'|'.join(ADVERBS)})\b", lambda found: ADVERBS[found[1]], text)
    text = re.sub(rf"^(every|ev)(!?) (?=(?:{'|'.join(HOURS)})\b)", r"\1\2 day ", text)
    return re.sub(r"^tonight\b", "today night", text)


def month_end(day: date) -> int:
    return calendar.monthrange(day.year, day.month)[1]


def later(day: date, unit: str, count: int) -> date:
    if unit == "day":
        return day + timedelta(count)
    first = date(day.year + (day.month - 1 + count) // 12, (day.month - 1 + count) % 12 + 1, 1)
    return first.replace(day=min(day.day, month_end(first)))


def iso(text: str) -> date | None:
    try:
        return date.fromisoformat(text) if re.fullmatch(r"\d{4}-\d\d-\d\d", text, re.ASCII) else None
    except ValueError:
        return None


def written(text: str) -> tuple[int, int, int | None] | None:
    """The month, day and maybe year of ``jan 27``, ``27 jan 2027``, ``2027-01-27``, ``2027/01/27`` or ``01/27/2027``."""
    if found := re.fullmatch(r"(\d{4})([-/])(\d\d)\2(\d\d)", text, re.ASCII):
        year, _, month, day = found.groups()
    elif found := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text, re.ASCII):
        month, day, year = found.groups()
        if int(month) > 12:
            month, day = day, month
        elif int(day) <= 12 and day != month:  # which is the month depends on a setting
            return None
    elif found := re.fullmatch(r"([a-z]+) (\d{1,2})(?:st|nd|rd|th)?(?:,? (\d{4}))?", text, re.ASCII):
        month, day, year = found.groups()
    elif found := re.fullmatch(r"(\d{1,2})(?:st|nd|rd|th)? ([a-z]+)(?:,? (\d{4}))?", text, re.ASCII):
        day, month, year = found.groups()
    else:
        return None
    month = MONTHS.get(month) or int(month) if month in MONTHS or month.isdecimal() else 0
    return (month, int(day), int(year) if year else None) if 1 <= month <= 12 and 1 <= int(day) <= calendar.monthrange(2024, month)[1] else None


def moment(text: str) -> datetime | None:
    """A due date in the data, a day or a day and time."""
    try:
        return datetime.fromisoformat(text) if re.fullmatch(r"\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\d)?", text, re.ASCII) else None
    except ValueError:
        return None


def on_day(text: str, today: date) -> date | None:
    """The day a text in small letters names; None when it is not one of the forms understood."""
    try:
        return named_day(text, today)
    except (ValueError, OverflowError):  # a day no calendar has, or after the year 9999
        return None


def named_day(text: str, today: date) -> date | None:
    monday = today - timedelta(today.weekday())
    fixed = {"today": 0, "tod": 0, "tomorrow": 1, "tom": 1, "yesterday": -1}
    if text in fixed:
        return today + timedelta(fixed[text])
    text = re.sub(rf"^(?:on |this (?=(?:{'|'.join(WEEKDAYS)})$))", "", text)
    if (found := re.fullmatch(r"([a-z]+),? (.+)", text)) and found[1] in WEEKDAYS and written(found[2]):
        day = named_day(found[2], today)
        return day if day.weekday() == WEEKDAYS[found[1]] else None
    if text.removeprefix("next ") in WEEKDAYS:
        weekday = WEEKDAYS[text.removeprefix("next ")]
        return monday + timedelta(7 + weekday) if text.startswith("next ") else today + timedelta((weekday - today.weekday() - 1) % 7 + 1)
    if text in ("weekend", "this weekend", "next weekend"):
        return today + timedelta((5 - today.weekday() - 1) % 7 + (8 if text[0] == "n" else 1))
    if text == "next week":
        return monday + timedelta(7)
    if text == "next month":
        return later(today, "month", 1)
    if text == "next year":
        return date(today.year + 1, 1, 1)
    if text == "end of month":
        return today.replace(day=month_end(today))
    if text.startswith("mid ") and text[4:] in MONTHS:
        found = date(today.year, MONTHS[text[4:]], 15)
        return found if found >= today else found.replace(year=today.year + 1)
    if found := re.fullmatch(r"(?:in |\+ ?)(\d{1,4}) (day|week|month|year)s?", text, re.ASCII):
        unit, size = UNITS[found[2]]
        return later(today, unit, int(found[1]) * size)
    if found := re.fullmatch(NTH, text, re.ASCII):
        if not 1 <= int(found[1]) <= 31:
            return None
        month = today.replace(day=1) if min(int(found[1]), month_end(today)) >= today.day else later(today.replace(day=1), "month", 1)
        return month.replace(day=min(int(found[1]), month_end(month)))
    if found := written(text):
        month, day, year = found
        if year:
            return date(year, month, day)
        years = (date(year, month, day) for year in range(today.year, today.year + 9) if day <= calendar.monthrange(year, month)[1])
        return next(found for found in years if found >= today)
    return None


def split_time(text: str) -> tuple[str, str] | None:
    """A text without the time in it, and that time ("" when it has none); None for a time no day has."""
    found = TIME.search(text)
    if not found:
        return text, ""
    if found["part"]:
        hour, minute = HOURS[found["part"]], 0
    else:
        hour, minute = int(found["h12"] or found["h24"] or found["hour"]), int(found["m12"] or found["m24"] or 0)
        if found["half"]:
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + (12 if found["half"] == "pm" else 0)
    if hour > 23 or minute > 59:
        return None
    return " ".join((text[: found.start()] + " " + text[found.end() :]).split()), f"T{hour:02}:{minute:02}:00"


class Rule:
    """What a recurring due date says: ``step``, a unit and how many, or ``fits``, whether a day is one of its days, of
    which every ``weeks``-th week counts."""

    def __init__(self, body: str, strict: bool, time: str) -> None:
        self.strict, self.time, self.step, self.fits, self.weeks = strict, time, None, None, 1
        if found := re.fullmatch(r"(?:(other|\d{1,3}) )?(day|week|month|year)s?", body, re.ASCII):
            count, (unit, size) = 2 if found[1] == "other" else int(found[1] or 1), UNITS[found[2]]
            self.step = (unit, count * size) if count else None
            return
        body = re.sub(r"^month on (?:the )?(?=\d|first |last )", "", body)
        if found := re.fullmatch(r"(?:(other|\d{1,2}) )?weeks? on (.+)|(other) (.+)", body, re.ASCII):
            self.weeks, body = 2 if "other" in (found[1], found[3]) else int(found[1] or 1), found[2] or found[4]
            if not self.weeks or not re.match(r"[a-z]", body):
                return
        items = re.split(r" ?, ?(?:and )?| and | ?& ?", body)
        if all(item in WEEKDAYS for item in items) or body in ("weekday", "workday", "weekend"):
            days = {5} if body == "weekend" else range(5) if body in ("weekday", "workday") else {WEEKDAYS[item] for item in items}
            self.fits = lambda day: day.weekday() in days
        elif all(re.fullmatch(r"([1-9]|[12]\d|3[01])((st|nd|rd|th)( day)?)?", item, re.ASCII) for item in items):
            numbers = {int(re.match(r"\d+", item)[0]) for item in items}
            self.fits = lambda day: day.day in numbers or day.day == month_end(day) and max(numbers) > day.day
        elif body == "last day":
            self.fits = lambda day: day.day == month_end(day)
        elif (found := re.fullmatch(r"(first|last|[1-5](?=st|nd|rd|th))(?:st|nd|rd|th)? ([a-z]+)", body, re.ASCII)) and found[2] in WEEKDAYS:
            weekday, place = WEEKDAYS[found[2]], {"first": 1, "last": 0}.get(found[1]) if found[1].isalpha() else int(found[1])
            self.fits = lambda day: day.weekday() == weekday and ((day.day + 6) // 7 == place if place else day.day + 7 > month_end(day))

    def first(self, start: date) -> date:
        """The first of its days from ``start`` on."""
        return start if self.step else next(day for day in (start + timedelta(ahead) for ahead in range(400)) if self.fits(day))

    def after(self, due: date, today: date, counted: date) -> date:
        """The first of its days after ``today``, for a task due on ``due`` completed today. The weeks are counted from ``counted``."""
        if self.step:
            base, (unit, count), turn = today if self.strict else due, self.step, 1
            if unit == "day" and base < today:
                turn = max(1, (today - base).days // count)
            while (found := later(base, unit, count * turn)) <= today:
                turn += 1
            return found
        found, week = self.first(max(due, today) + timedelta(1)), counted - timedelta(counted.weekday())
        while (found - week).days // 7 % self.weeks:
            found = self.first(found + timedelta(1))
        return found


def recurrence(text: str) -> tuple[Rule, str | None, str | None] | None:
    """The rule of a text, and the words after its ``starting`` and ``ending``."""
    given = split_time(spelled(text))
    found = given and re.fullmatch(r"(?:every|ev)(!?) (.+?)(?: (?:starting|from) (.+?))?(?: (?:ending|until) (.+?))?", given[0], re.ASCII)
    if not found or len(text) > 150 or found[4] and not written(found[4]):
        return None
    rule = Rule(found[2], bool(found[1]), given[1])
    return (rule, found[3], found[4]) if rule.step or rule.fits else None


def due_of(text: str, today: date) -> dict | None:
    """The due date a text says, as the data holds it; None when it is not one of the forms understood."""
    text, typed = spelled(text), text.strip()
    if len(typed) > 150:
        return None
    if found := re.fullmatch(r"(\d{4}-\d\d-\d\d)t(\d\d:\d\d)(?::00)?", text, re.ASCII):
        text = f"{found[1]} {found[2]}"
    try:
        if found := re.fullmatch(r"(?:in |\+ ?)(\d{1,4}) (hour|minute|min)s?", text, re.ASCII):
            moment = datetime(today.year, today.month, today.day) + timedelta(**{"hours" if found[2] == "hour" else "minutes": int(found[1])})
            return {"date": moment.isoformat()}
        if read := recurrence(typed):
            rule, start, end = read
            begins = on_day(start, today) if start else today
            until = begins and end and on_day(end, begins)
            if not begins or end and not until:
                return None
            first = rule.first(begins + timedelta(1)) + timedelta(7 * (rule.weeks - 1)) if rule.weeks > 1 and not start else rule.first(begins)
            if until and first > until:
                return None
            return {"date": first.isoformat() + rule.time, "recurring": typed} | ({"until": until.isoformat()} if until else {})
    except (ValueError, OverflowError):  # after the year 9999
        return None
    given = split_time(text)
    if not given:
        return None
    day = on_day(given[0], today) if given[0] else today if given[1] else None
    return {"date": day.isoformat() + given[1]} if day else None


def moment_of(text: str) -> date | datetime:
    """A date, or a date and time, as one end of a search. The very start or end of a day is that day."""
    try:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d([T ]\d\d:\d\d\S*)?", text, re.ASCII):
            raise ValueError
        found = datetime.fromisoformat(text)
    except ValueError as error:
        raise Fail("Use a YYYY-MM-DD date, or an ISO 8601 date-time such as 2026-12-18T09:30:00Z.") from error
    return found.date() if found.strftime("%H:%M") == "23:59" or not (found.hour or found.minute or found.second) else found


# ----------------------------------------------------------------------------------------------------


class Todoist(apps.App):
    def check_state(self) -> None:
        state = self.state
        if found := apps.problem(DATA, state, "the data", {}):
            raise ValueError(found)
        for key in ("people", "sections", "labels", "tasks", "comments", "occurrences"):
            state.setdefault(key, [])

        def need(true: object, message: str) -> None:
            if not true:
                raise ValueError(message)

        try:
            self.zone = ZoneInfo(state["user"]["timezone"])
        except (ZoneInfoNotFoundError, ValueError, OSError) as error:
            raise ValueError(f"the user's timezone {state['user']['timezone']!r} is not one") from error
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=self.zone).astimezone(UTC)
        self.me = state["user"]["id"]
        self.people = {person["id"]: person for person in [state["user"], *state["people"]]}
        need(len(self.people) == 1 + len(state["people"]), "two people have the same id")
        need(len({person["email"].lower() for person in self.people.values()}) == len(self.people), "two people have the same email")
        for kind in ("projects", "sections", "labels", "tasks", "comments"):
            setattr(self, kind, {item["id"]: item for item in state[kind]})
        ids = [item["id"] for kind in ("projects", "sections", "labels", "tasks", "comments") for item in state[kind]]
        need(len(set(ids)) == len(ids), "two things have the same id")

        def stamped(item: dict, *keys: str) -> None:
            for key in keys:
                if key in item:
                    need(datetime.strptime(item[key], STAMP).replace(tzinfo=UTC) <= self.now, f"{item} has a {key} after now")

        def climb(items: dict, item: dict) -> list[dict]:
            above = []
            while "parent" in item:
                need(item["parent"] in items, f"{item['id']} has a parent that is not there")
                item = items[item["parent"]]
                need(item not in above, f"{item['id']} is above itself")
                above.append(item)
            return above

        inboxes = [project for project in state["projects"] if project.get("inbox")]
        need(len(inboxes) == 1, "one project must be the inbox")
        self.inbox = inboxes[0]
        need(not {"parent", "members", "archived"} & set(self.inbox), "the inbox has no parent and no members, and is not archived")
        for project in state["projects"]:
            members = project.get("members")
            need(members is None or self.me in members and len(set(members)) == len(members) > 1 and set(members) <= set(self.people), f"{project['name']}'s members are the user and others, once each")
            above = climb(self.projects, project)
            need(self.inbox not in above and (project.get("archived") or not any(parent.get("archived") for parent in above)), f"{project['name']} is in the inbox or in an archived project")
        for section in state["sections"]:
            need(section["project"] in self.projects, f"the section {section['name']} has no project")
        names = [fold(label["name"]) for label in state["labels"]]
        need(len(set(names)) == len(names), "two labels have the same name")
        for task in state["tasks"]:
            title, project = f"the task {task['id']}", self.projects.get(task["project"])
            need(project, f"{title} has no project")
            need("section" not in task or task["section"] in self.sections and self.sections[task["section"]]["project"] == task["project"], f"{title}'s section is not in its project")
            above = climb(self.tasks, task)
            need(len(above) <= LEVELS, f"{title} is more than {LEVELS} levels deep")
            if above:
                need(all(above[0].get(key) == task.get(key) for key in ("project", "section")), f"{title} is not where its parent is")
                need("completed" in task or "completed" not in above[0], f"{title} is open and its parent completed")
            need("assignee" not in task or task["assignee"] in project.get("members", []), f"{title}'s assignee is not a member of its project")
            need("assigned_by" not in task or "assignee" in task and task["assigned_by"] in self.people, f"{title}'s assigned_by is nobody")
            need(task.get("added_by", self.me) in self.people, f"{title}'s added_by is nobody")
            need(len(set(task.get("labels", []))) == len(task.get("labels", [])), f"{title} has a label twice")
            stamped(task, "added", "completed")
            need(task["added"] <= task.get("completed", task["added"]), f"{title} is completed before it is added")
            need("deadline" not in task or iso(task["deadline"]), f"{title}'s deadline is not a date")
            if "duration" in task:
                try:
                    need(duration(title, task["duration"]) == task["duration"], f"{title}'s duration is not in its short form")
                except Fail as failure:
                    raise ValueError(str(failure)) from failure
            if due := task.get("due"):
                need(moment(due["date"]), f"{title}'s due date is not a date")
                read = recurrence(due["recurring"]) if "recurring" in due else None
                need("recurring" not in due or read, f"{title}'s recurring is not understood")
                need(("until" in due) == bool(read and read[2]), f"{title}'s until is there when, and only when, its recurring ends")
                if "until" in due:
                    until, (month, day, year) = iso(due["until"]), written(read[2])
                    need(until and (until.month, until.day, until.year) == (month, day, year or until.year), f"{title}'s until is not the end its recurring says")
                    need(due["date"][:10] <= due["until"], f"{title} is due after its until")
                counted = iso(due.get("counts_from", due["date"][:10]))
                need("counts_from" not in due or read and read[0].weeks > 1, f"{title}'s counts_from is only for every other week")
                need(not read or read[0].weeks == 1 or counted and read[0].fits(counted), f"{title} is off its days, so it needs a counts_from that is one of them")
        for comment in state["comments"]:
            need(("task" in comment) != ("project" in comment), f"the comment {comment['id']} is on a task or on a project")
            need(comment.get("task") in self.tasks or comment.get("project") in self.projects, f"the comment {comment['id']} is on nothing")
            need({comment["by"], *comment.get("notified", [])} <= set(self.people), f"the comment {comment['id']} is by or for nobody")
            stamped(comment, "posted")
        for occurrence in state["occurrences"]:
            need(occurrence["task"] in self.tasks, "an occurrence is of no task")
            need(moment(occurrence["due"]) and recurrence(occurrence["recurring"]), "an occurrence's due date is no date, or its recurring is not understood")
            stamped(occurrence, "completed")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        def fixed(name: str, value, schema: dict):
            if name == "limit" and type(value) is int and value > schema["maximum"]:
                return schema["maximum"]
            if name == "color":
                key = value.lower().replace(" ", "_") if isinstance(value, str) and "_" not in value else str(value).lower()
                return key if key in COLORS else None
            if value is None and tool["name"] == "update-tasks" and name in ("dueString", "deadlineDate", "responsibleUser"):
                return "unassign" if name == "responsibleUser" else "remove"
            return "" if value is None and tool["name"] == "update-projects" and name == "description" else value

        def walk(value, schema: dict):
            known = schema.get("properties", {})
            if isinstance(value, dict):
                value = {name: fixed(name, item, known[name]) if name in known else item for name, item in value.items()}
                return {name: walk(item, known.get(name, {})) for name, item in value.items() if name != "color" or item is not None}
            return [walk(item, schema.get("items", {})) for item in value] if isinstance(value, list) and "items" in schema else value

        return walk(arguments, tool["inputSchema"])

    # ------------------------------------------------------------------------------------------------
    # What the tools share.

    def new_id(self) -> str:
        letters = "23456789CFGHJMPQRVWXcfghjmpqrvwx"
        while True:
            digest = hashlib.sha256(f"todoist {self.new_number()}".encode()).digest()
            made = "6g" + "".join(letters[byte % 32] for byte in digest[:14])
            if not any(made in kind for kind in (self.projects, self.sections, self.labels, self.tasks, self.comments)):
                return made

    def stamp(self) -> str:
        return self.now.strftime(STAMP)

    def add(self, kind: str, item: dict) -> dict:
        """One more of a kind, without the fields it does not have."""
        item = {"id": self.new_id()} | {key: value for key, value in item.items() if value not in (None, "", [], False)}
        self.state[kind].append(item)
        getattr(self, kind)[item["id"]] = item
        return item

    @staticmethod
    def put(item: dict, changes: dict) -> None:
        for key, value in changes.items():
            if value in (None, "", [], False):
                item.pop(key, None)
            else:
                item[key] = value

    @staticmethod
    def batch(items: list, act, name) -> tuple[list, list[dict]]:
        """What ``act`` gives for each item, and the failures of those it fails on."""
        done, failures = [], []
        for item in items:
            try:
                done.append(act(item))
            except Fail as failure:
                failures.append({"item": name(item), "error": failure.listed()})
        return done, failures

    @staticmethod
    def counted(kind: str, items: list, done: list, failures: list[dict], **more) -> dict:
        return {kind: done, **more, "failures": failures, "totalRequested": len(items), "successCount": len(done), "failureCount": len(failures)}

    @staticmethod
    def page(items: list[dict], limit: int, cursor: str | None) -> dict:
        """Some of ``items`` from the one the cursor names, and the next cursor."""
        start = 0
        if cursor and cursor.strip() not in ("", "0"):
            try:
                code = cursor.removeprefix("resume:")
                read = json.loads(base64.b64decode(code + "=" * (-len(code) % 4), b"-_", validate=True))
                name = read["next"] if cursor.startswith("resume:") and isinstance(read, dict) else None
            except (ValueError, KeyError, RecursionError):
                name = None
            if not isinstance(name, str):
                raise Fail("Invalid cursor. Pass the nextCursor from the previous call unchanged, with the same parameters.")
            start = next((index for index, item in enumerate(items) if item["id"] == name), None)
            if start is None:
                raise Fail("The item this cursor resumes at is no longer in the list, for example because it or its parent was completed, moved or deleted. Search again without a cursor.")
        more = len(items) > start + limit
        after = "resume:" + base64.urlsafe_b64encode(json.dumps({"next": items[start + limit]["id"]}, separators=(",", ":")).encode()).decode().rstrip("=") if more else None
        return {"items": items[start : start + limit], "nextCursor": after, "hasMore": more}

    def checked(self, kind: str, text: str | None) -> str | None:
        if text is not None and (len(text) > LIMITS[kind] or not text.strip() and kind != "description"):
            raise invalid()
        return text

    def project(self, key: str) -> dict:
        """The project an id, or ``inbox``, names."""
        if key.lower() == "inbox":
            return self.inbox
        if key not in self.projects:
            raise Fail(
                f"Project {key} was not found. It isn't one of the user's projects or a workspace project they can join: the ID may be wrong, the project may "
                "have been archived or deleted, or it may be restricted to people who were invited.", whole=True)
        return self.projects[key]

    def open_project(self, key: str) -> dict:
        project = self.project(key)
        if project.get("archived"):
            raise invalid(f'The project "{project["name"]}" is archived: unarchive it first')
        return project

    def task(self, key: str) -> dict:
        """A task that can be changed."""
        if key not in self.tasks:
            raise missing("Task not found")
        self.open_project(self.tasks[key]["project"])
        return self.tasks[key]

    def under(self, kind: str, key: str) -> list[dict]:
        """An item and all below it."""
        found, below = [getattr(self, kind)[key]], {}
        for item in self.state[kind]:
            below.setdefault(item.get("parent"), []).append(item)
        for item in found:
            found += below.get(item["id"], [])
        return found

    def active(self) -> list[dict]:
        return [task for task in self.state["tasks"] if "completed" not in task and not self.projects[task["project"]].get("archived")]

    def local(self, stamp: str) -> date:
        """The user's day at a time in the data."""
        return datetime.strptime(stamp, STAMP).replace(tzinfo=UTC).astimezone(self.zone).date()

    # ------------------------------------------------------------------------------------------------
    # People, as src/utils/user-resolver.ts and assignment-validator.ts find them.

    def everyone(self) -> list[dict]:
        """The user, and who shares an active project with them."""
        members = [key for project in self.state["projects"] if not project.get("archived") for key in project.get("members", [])]
        return [self.people[key] for key in dict.fromkeys(members if self.me in members else [self.me, *members])]

    @staticmethod
    def like_id(text: str) -> bool:
        return bool(re.fullmatch(r"\d+|(?=.*-)[a-f0-9-]{8,}|(?=.*[0-9_])[a-z0-9_]{6,}", text, re.ASCII | re.IGNORECASE))

    def exact(self, people: list[dict], text: str) -> list[dict]:
        if found := [person for person in people if person["id"] == text]:
            return found
        if self.like_id(text):
            return []
        return [person for person in people if fold(person["name"]) == fold(text)] or [person for person in people if person["email"].lower() == text.lower()]

    @staticmethod
    def only(people: list[dict], text: str) -> dict | None:
        if len(people) > 1:
            listed = ", ".join(f"{quote(person['name'])} (ID {person['id']})" for person in people[:5])
            rest = f" and {len(people) - 5} more" if len(people) > 5 else ""
            then = ", or search for them with find-project-collaborators." if rest else "."
            raise Fail(f"{quote(text)} matches {len(people)} people: {listed}{rest}. Retry with the ID of the one you mean{then}", whole=True)
        return people[0] if people else None

    def person(self, text: str) -> dict | None:
        text, people = text.strip(), self.everyone()
        if text.lower() == "me" or not text:
            return self.state["user"] if text else None
        found = self.exact(people, text)
        if not found and not self.like_id(text):
            found = [person for person in people if fold(text) in fold(person["name"])] or [person for person in people if text.lower() in person["email"].lower()]
        return self.only(found, text)

    def wanted(self, text: str | None) -> dict | None:
        """The person a search asks for."""
        if text and not (found := self.person(text)):
            raise Fail(f'Could not find user: "{text}". Make sure the user is a collaborator on a shared project.')
        return found if text else None

    def assignee(self, prefix: str, project: dict, text: str) -> str:
        """The id of who a task in ``project`` is to be assigned to."""
        if project is self.inbox:
            raise Fail(prefix + "Tasks in the Inbox cannot have assignees: the Inbox cannot be shared. Move the task to a shared project first.")
        if "members" not in project:
            raise Fail(
                f"{prefix}Project {quote(project['name'])} is not shared. Task assignments require a shared project with collaborators. Share the project with at least one "
                "other person to enable assignments.. Share the project with at least one collaborator to enable assignments")
        members = [self.people[key] for key in project["members"]]
        try:
            found = (self.only(self.exact(members, text.strip()), text.strip()) if text.strip().lower() != "me" else None) or self.person(text)
        except Fail as failure:
            raise Fail(f"{prefix}{failure}", whole=True) from failure
        if not found and not self.like_id(text.strip()):
            raise Fail(
                f'{prefix}User "{text}" not found. Check the spelling of the user name or email. Ensure the user is a collaborator on at least one shared project. '
                "Try using the user's full email address")
        if found not in members:
            raise Fail(
                f"{prefix}User {quote(found['name'] if found else text.strip())} is not a collaborator on project {quote(project['name'])}. Invite the user to collaborate on this "
                "project first. Check if the user has been removed from the project. Verify you have permission to see project collaborators")
        return found["id"]

    # ------------------------------------------------------------------------------------------------
    # What the tools show, as src/tool-helpers.ts maps it.

    @staticmethod
    def show_task(task: dict) -> dict:
        due = task.get("due", {})
        return {
            "id": task["id"], "content": task["content"], "description": task.get("description"), "dueDate": due.get("date"), "recurring": due.get("recurring"),
            "deadlineDate": task.get("deadline"), "priority": task.get("priority", "p4"), "projectId": task["project"], "sectionId": task.get("section"),
            "parentId": task.get("parent"), "labels": task.get("labels"), "duration": task.get("duration"), "responsibleUid": task.get("assignee"),
            "assignedByUid": task.get("assigned_by"), "checked": "completed" in task or None, "completedAt": task["completed"][:-1] + ".000Z" if "completed" in task else None,
        }

    def show_tasks(self, page: dict, **more) -> dict:
        return {"tasks": [self.show_task(task) for task in page.pop("items")], **page, **more}

    def siblings(self, project: dict) -> list[dict]:
        return [other for other in self.state["projects"] if other.get("parent") == project.get("parent") and bool(other.get("archived")) == bool(project.get("archived"))]

    def show_project(self, project: dict) -> dict:
        return {
            "id": project["id"], "name": project["name"], "description": project.get("description", ""), "color": project.get("color", "charcoal"),
            "isFavorite": project.get("favorite", False), "isShared": "members" in project, "parentId": project.get("parent"), "inboxProject": project is self.inbox,
            "viewStyle": project.get("view", "list"), "childOrder": self.siblings(project).index(project), "isArchived": project.get("archived", False),
        }

    def show_section(self, section: dict) -> dict:
        order = [other["id"] for other in self.state["sections"] if other["project"] == section["project"]].index(section["id"]) + 1
        return {"id": section["id"], "name": section["name"], "sectionOrder": order, "description": section.get("description")}

    @staticmethod
    def show_comment(comment: dict) -> dict:
        return {
            "id": comment["id"], "taskId": comment.get("task"), "projectId": comment.get("project"), "content": comment["content"],
            "postedAt": comment["posted"][:-1] + ".000Z", "postedUid": comment["by"], "notifiedUserIds": comment.get("notified") or None,
        }

    def show_label(self, label: dict) -> dict:
        order = [other["id"] for other in self.state["labels"]].index(label["id"]) + 1
        return {"id": label["id"], "name": label["name"], "color": label.get("color", "charcoal"), "order": order, "isFavorite": label.get("favorite", False)}

    # ------------------------------------------------------------------------------------------------
    # Todoist's filters: src/utils/filter-query-definitions.ts of its SDK, and the help page on them.

    def filtered(self, query: str) -> set[str]:
        """The ids of the active tasks a filter finds. Its operators are worked off a stack, so no filter is too deep."""
        everything = {task["id"]: task for task in self.active()}
        values, waiting, open_place, rank = [], [], True, {"|": 1, "&": 2, "!": 3}

        def apply() -> None:
            operator, right = waiting.pop(), values.pop()
            values.append(set(everything) - right if operator == "!" else values.pop() & right if operator == "&" else values.pop() | right)

        for token in re.findall(r"[()&|!,]|(?:[^()&|!,\\]|\\.|\\$)+", query, re.DOTALL):
            if not token.strip():
                continue
            if token == ",":
                raise Fail('Filters of several lists, parted by commas, are not available here: join them with |, as in "p1 | overdue".')
            if open_place != (token in "(!" or token not in rank and token != ")"):
                raise bad_query()
            if token in "(!":
                waiting.append(token)
                continue
            if token in "&|":
                while waiting and waiting[-1] != "(" and rank[waiting[-1]] >= rank[token]:
                    apply()
                waiting.append(token)
                open_place = True
                continue
            if token == ")":
                while waiting and waiting[-1] != "(":
                    apply()
                if not waiting:
                    raise bad_query()
                waiting.pop()
            else:
                test = self.condition(token.strip())
                values.append({key for key, task in everything.items() if test(task)})
                open_place = False
            while waiting and waiting[-1] == "!":
                apply()
        if open_place or "(" in waiting:
            raise bad_query()
        while waiting:
            apply()
        return values[0]

    def condition(self, raw: str):
        """Whether a task meets one condition of a filter."""
        # A star that is escaped stays so, for unstarred().
        raw = re.sub(r"\\([^*])", r"\1", raw, flags=re.DOTALL)
        text = " ".join(raw.lower().split())

        def due(task: dict) -> str:
            return task["due"]["date"][:10] if "due" in task else task.get("deadline", "")

        def scheduled(task: dict) -> str:
            return task["due"]["date"][:10] if "due" in task else ""

        def deadline(task: dict) -> str:
            return task.get("deadline", "")

        def day(said: str) -> str:
            if ago := re.fullmatch(r"([+-]?)(\d{1,4}) days?", said, re.ASCII):
                try:
                    found = self.today + timedelta(int(ago[1] + ago[2]))
                except OverflowError:
                    found = None
            else:
                found = later(self.today.replace(day=1), "month", 1) if said == "first day" else on_day(spelled(said), self.today)
            if not found:
                raise bad_query(raw)
            return found.isoformat()

        def compared(field, how: str | None, said: str):
            limit = day(said)
            return lambda task: (value := field(task)) and (value < limit if how == "before" else value > limit if how == "after" else value == limit)

        fixed = {
            "all": lambda task: True, "view all": lambda task: True, "no priority": lambda task: "p4" == task.get("priority", "p4"), "no labels": lambda task: not task.get("labels"),
            "no label": lambda task: not task.get("labels"), "recurring": lambda task: "recurring" in task.get("due", {}), "no date": lambda task: "due" not in task,
            "no due date": lambda task: "due" not in task, "no deadline": lambda task: "deadline" not in task, "no time": lambda task: "due" in task and "T" not in task["due"]["date"],
            "shared": lambda task: "members" in self.projects[task["project"]], "assigned": lambda task: "assignee" in task, "subtask": lambda task: "parent" in task,
            "to me": lambda task: task.get("assignee") == self.me, "to others": lambda task: task.get("assignee", self.me) != self.me,
        } | dict.fromkeys(("overdue", "over due", "od"), lambda task: "" < due(task) < self.today.isoformat())
        if text in fixed:
            return fixed[text]
        if found := re.fullmatch(r"(?:priority |p)([1-4])", text):
            return lambda task: task.get("priority", "p4") == "p" + found[1]
        if found := re.fullmatch(r"(?:(?:next|within) )?(-?)(\d{1,4}) days?", text, re.ASCII):
            count, today = int(found[2]), self.today.isoformat()
            if found[1]:
                return lambda task, since=day(f"-{count} days"): since <= due(task) < today
            return lambda task, until=day(f"{count} days"): today <= due(task) < until
        if found := re.fullmatch(r"(due|date|deadline)(?: (before|after))?: ?(.+)", text):
            return compared({"due": due, "date": scheduled, "deadline": deadline}[found[1]], found[2], found[3])
        if found := re.fullmatch(r"(?:assigned to:|\+) ?(.+)", text):
            if found[1] == "others":
                return fixed["to others"]
            if not (person := self.person(found[1])):
                raise bad_query(raw)
            return lambda task: task.get("assignee") == person["id"]
        if found := re.fullmatch(r"(?:search|q): ?(.+)", raw, re.DOTALL | re.IGNORECASE):
            return self.has_words(found[1])
        if found := re.fullmatch(r"(@|%|label:|#|project:|/)(.+)", raw, re.DOTALL | re.IGNORECASE):
            name = unstarred(found[2].strip())
            if found[1] in "@%" or found[1][0] in "lL":
                return lambda task: name in map(fold, task.get("labels", []))
            kind = "section" if found[1] == "/" else "project"
            ids = [one["id"] for one in self.state[kind + "s"] if fold(one["name"]) == name and not one.get("archived")]
            if not ids:
                raise bad_query(raw)
            return lambda task: task.get(kind) in ids
        return compared(due, None, text)

    @staticmethod
    def has_words(text: str):
        """Whether a task has every word of a search."""
        wanted = list(dict.fromkeys(apps.terms(text)))
        if not wanted:
            raise Fail("This search has no word in it: search for a word of the task, or list the tasks without searchText.")
        return lambda task: all(apps.has(word, task["content"], task.get("description", ""), start=True) for word in wanted)

    @staticmethod
    def has_labels(labels: list[str] | None, operator: str | None):
        wanted = [fold(label.strip().removeprefix("@")) for label in labels or []]
        return lambda task: not wanted or (all if operator == "and" else any)(label in [fold(name) for name in task.get("labels", [])] for label in wanted)

    def meant_for(self, person: dict | None, filtering: str | None):
        """Whose tasks a search finds: by default the user's and nobody's."""
        if person and person["id"] != self.me:
            return lambda task: task.get("assignee") == person["id"]
        if not person and filtering in ("all", "assigned"):
            return lambda task: filtering == "all" or task.get("assignee", self.me) != self.me
        return lambda task: task.get("assignee", self.me) == self.me

    # ------------------------------------------------------------------------------------------------
    # Tasks.

    def date_fields(self, given: dict) -> dict:
        """The due date, deadline and duration a task is given, as the data holds them."""
        fields = {}
        if "dueString" in given:
            fields["due"] = None if given["dueString"].strip().lower() in ("remove", "no date") else due_of(given["dueString"], self.today)
            if not fields["due"] and given["dueString"].strip().lower() not in ("remove", "no date"):
                raise bad_date()
        if "deadlineDate" in given:
            fields["deadline"] = None if given["deadlineDate"].strip().lower() in ("remove", "no date", "no deadline") else given["deadlineDate"]
            if fields["deadline"] and not iso(fields["deadline"]):
                raise bad_date()
        if "duration" in given:
            fields["duration"] = given["duration"]
        if self.state["user"]["plan"] == "free" and (fields.get("deadline") or fields.get("duration")):
            raise Fail("Premium only feature", 403, 32, "PREMIUM_ONLY")
        return fields

    def label_names(self, labels: list[str]) -> list[str]:
        return list(dict.fromkeys(self.checked("label", label) for label in labels))

    def destination(self, project: str | None, section: str | None, parent: str | None) -> dict:
        """Where a task goes: under a parent, in a section or in a project, which must agree when several are given."""
        if section and section not in self.sections:
            raise missing("Section not found")
        if parent and parent not in self.tasks:
            raise missing("Task not found")
        if parent:
            above = self.tasks[parent]
            place = {"project": above["project"], "section": above.get("section"), "parent": parent}
            if "completed" in above:
                raise invalid("The parent task is completed")
        else:
            place = {"project": self.sections[section]["project"] if section else self.project(project or "inbox")["id"], "section": section or None, "parent": None}
        self.open_project(place["project"])
        if project and self.project(project)["id"] != place["project"] or section and section != place["section"]:
            raise invalid("The project, section and parent do not belong together")
        return place

    def depth(self, task: str | None) -> int:
        count = 0
        while task:
            task, count = self.tasks[task].get("parent"), count + 1
        return count

    def room(self, project: str, more: int) -> None:
        if more + sum(task["project"] == project and "completed" not in task for task in self.state["tasks"]) > TASKS:
            raise Fail("Maximum number of items exceeded", 403, 49, "MAX_ITEMS_LIMIT_REACHED")

    def place(self, task: dict, order: int | None = None) -> None:
        """Puts a task last of its siblings, or at the ``order``-th place among them."""
        rows = self.state["tasks"]
        rows.remove(task)
        beside = [row for row in rows if "completed" not in row and all(row.get(key) == task.get(key) for key in ("project", "section", "parent"))]
        before = beside[max(order, 1) - 1] if order is not None and max(order, 1) <= len(beside) else None
        rows.insert(next(index for index, row in enumerate(rows) if row is before) if before else len(rows), task)

    @tool
    def add_tasks(self, tasks):
        def add(given: dict) -> dict:
            given = {key: value for key, value in given.items() if value != ""}
            content, prefix = given["content"], f'Task "{given["content"]}"'
            project = given.get("projectId") if given.get("projectId", "inbox").lower() != "inbox" else None
            section, parent = given.get("sectionId"), given.get("parentId")
            if project and self.project(project).get("archived"):
                raise Fail(f'{prefix}: Cannot create task in archived project "{self.projects[project]["name"]}"')
            who = given.get("responsibleUser")
            if who and not (project or section or parent):
                raise Fail(f"{prefix}: Cannot assign tasks without specifying project context. Please specify a projectId, sectionId, or parentId.")
            if "duration" in given:
                given["duration"] = duration(prefix, given["duration"])
            if who:
                if not project and parent and parent not in self.tasks:
                    raise Fail(f'{prefix}: Parent task "{parent}" not found')
                where = project or (self.tasks[parent] if parent else self.sections.get(section, {})).get("project")
                if not where:
                    raise missing("Section not found")
                who = self.assignee(f"{prefix}: ", self.projects[where], who)
            place = self.destination(given.get("projectId"), section, parent)
            if self.depth(parent) > LEVELS:
                raise invalid("Maximum level of subtasks exceeded")
            try:
                dates = self.date_fields(given)
            except Fail as failure:
                if failure.tag != "INVALID_DATE" or "dueString" not in given or "deadlineDate" in given:
                    raise
                said = given["dueString"].strip()
                rest = re.sub(r"^recurring(?:\s+|$)", "", said, flags=re.IGNORECASE)
                why = DUE_HELP if rest == said else f"Use Todoist recurrence syntax, for example `{rest}`; don't prefix it with `recurring`." if rest else "Use a complete Todoist recurrence expression; `recurring` alone is not valid."
                raise Fail(f"{prefix} wasn't created because `dueString` could not be parsed. {why} Change only `dueString` and retry.", whole=True) from failure
            fields = {
                "content": self.checked("content", content), **place, "added": self.stamp(), "description": self.checked("description", given.get("description")),
                "priority": given.get("priority"), "labels": self.label_names(given.get("labels", [])), **dates, "assignee": who, "assigned_by": who and self.me, "added_by": self.me,
            }
            self.room(place["project"], 1)
            task = self.add("tasks", fields)
            self.place(task, given.get("order"))
            return self.show_task(task)

        return self.counted("tasks", tasks, *self.batch(tasks, add, lambda given: given["content"]))

    @tool
    def complete_tasks(self, ids):
        opened = {key for key in ids if key in self.tasks and "completed" not in self.tasks[key] and not self.projects[self.tasks[key]["project"]].get("archived")}
        closed = set()

        def close(key: str) -> str:
            if key not in opened:
                raise Fail("Task not found, or already completed. Look for it with find-tasks, or find-completed-tasks if it may be done.")
            task = self.tasks[key]
            if key in closed or "completed" in task:
                return key
            closed.add(key)
            if following := self.following(task.get("due", {})):
                self.state["occurrences"].append({"task": key, "due": task["due"]["date"], "recurring": task["due"]["recurring"], "completed": self.stamp()})
                task["due"]["date"] = following
                task["due"].pop("counts_from", None)
            else:
                for one in self.under("tasks", key):
                    one.setdefault("completed", self.stamp())
            return key

        return self.counted("completed", ids, *self.batch(ids, close, lambda key: key))

    def following(self, due: dict) -> str | None:
        """The next date of a recurring task completed today, if it has one."""
        if "recurring" not in due:
            return None
        rule, was = recurrence(due["recurring"])[0], due["date"][:10]
        try:
            day = rule.after(iso(was), self.today, iso(due.get("counts_from", was)))
        except (ValueError, OverflowError):  # after the year 9999
            return None
        return day.isoformat() + rule.time if day.isoformat() <= due.get("until", "9999-12-31") else None

    @tool
    def uncomplete_tasks(self, ids):
        def reopen(key: str) -> str:
            if key not in self.tasks:
                raise Fail("Item not found", 400, 22, "ITEM_NOT_FOUND")
            task, closed = self.task(key), []
            while task:
                closed += [task] if "completed" in task else []
                task = self.tasks.get(task.get("parent"))
            if closed:
                self.room(closed[0]["project"], len(closed))
            for one in closed:
                del one["completed"]
                self.place(one)
            return key

        return self.counted("uncompleted", ids, *self.batch(ids, reopen, lambda key: key))

    def move(self, task: dict, place: dict) -> None:
        """Moves a task, with all below it, to the end of another place."""
        below = self.under("tasks", task["id"])
        if place["parent"] in [one["id"] for one in below]:
            raise invalid("A task cannot be moved under itself")
        if self.depth(place["parent"]) + max(self.depth(one["id"]) for one in below) - self.depth(task["id"]) > LEVELS:
            raise invalid("Maximum level of subtasks exceeded")
        if place["project"] != task["project"]:
            self.room(place["project"], sum("completed" not in one for one in below))
        for one in below:
            self.put(one, {"project": place["project"], "section": place["section"]})
            if one.get("assignee") not in self.projects[place["project"]].get("members", []):
                self.put(one, {"assignee": None, "assigned_by": None})
        self.put(task, {"parent": place["parent"]})
        self.place(task)

    @tool
    def update_tasks(self, tasks):
        shown, failures, skipped, redundant = [], [], 0, 0
        for given in tasks:
            key, moved = given["id"], False
            if not set(given) - {"id", "replaceRecurrence"}:
                skipped += 1
                continue
            try:
                prefix, who, given = f"Task {key}", given.get("responsibleUser"), dict(given)
                if given.get("duration"):
                    given["duration"] = duration(prefix, given["duration"])
                else:
                    given.pop("duration", None)
                if who is not None and who != "unassign":
                    if key not in self.tasks:
                        raise Fail(
                            f'{prefix}: Task "{key}" not found or not accessible. Verify the task ID is correct. Check if the task has been deleted. Ensure you have access to the task')
                    who = self.assignee(f"{prefix}: ", self.projects[self.tasks[key]["project"]], who)
                task, said = self.task(key), given.get("dueString", "remove").strip().lower()
                if "recurring" in task.get("due", {}) and said not in ("remove", "no date") and not given.get("replaceRecurrence"):
                    raise Fail(
                        f'Task {key} recurs ("{task["due"]["recurring"]}"). dueString would replace that rule and make it a one-time task, so nothing was changed. To move it to '
                        "another date or time, use reschedule-tasks (it also accepts duration). To change or drop the recurrence on purpose, resend with replaceRecurrence: true.", whole=True)
                asked = {name: given[name + "Id"] for name in ("project", "section", "parent") if given.get(name + "Id")}
                if asked.get("project", "").lower() == "inbox":
                    asked["project"] = self.inbox["id"]
                # One place is the task's own only when all of it is; of several, those that are its own are left out.
                own = {"project": ("section", "parent"), "section": ("parent",), "parent": ()}
                left = {name: value for name, value in asked.items() if task.get(name) != value or len(asked) == 1 and any(other in task for other in own[name])}
                redundant += len(left) < len(asked)
                if len(left) > 1:
                    raise Fail(
                        f"Task {key}: Only one of projectId, sectionId, or parentId can be specified at a time. The Todoist API requires exactly one destination for move operations.")
                if left:
                    self.move(task, self.destination(left.get("project"), left.get("section"), left.get("parent")))
                    moved = True
                changes = self.date_fields(given)
                if "content" in given:
                    changes["content"] = self.checked("content", given["content"])
                if "description" in given:
                    changes["description"] = self.checked("description", given["description"])
                if "priority" in given:
                    changes["priority"] = given["priority"]
                if "labels" in given:
                    changes["labels"] = self.label_names(given["labels"])
                if who == "unassign":
                    changes |= {"assignee": None, "assigned_by": None}
                elif who:
                    if who not in self.projects[task["project"]].get("members", []):
                        raise invalid("The user is not a collaborator on the project the task was moved to")
                    changes |= {"assignee": who, "assigned_by": self.me}
                self.put(task, changes)
                if "order" in given:
                    self.place(task, given["order"])
                shown.append(self.show_task(task))
            except Fail as failure:
                if moved:
                    shown.append(self.show_task(task))
                    failures.append({"item": key, "error": f"Move applied; field update failed: {failure.listed()}", "code": "PARTIAL_MOVE_APPLIED"})
                else:
                    failures.append({"item": key, "error": failure.listed()})
        counts = {"updateCount": len(shown), "skippedCount": skipped, "failureCount": len(failures), "redundantMovesSkipped": redundant}
        return {"tasks": shown, "updatedTaskIds": [task["id"] for task in shown], "failures": failures, "appliedOperations": counts}

    @tool
    def reschedule_tasks(self, tasks):
        lasting = [duration(f"Task {given['id']}", given["duration"]) if given.get("duration") else None for given in tasks]
        changed = []

        def reschedule(pair: tuple[dict, str | None]) -> None:
            given, length = pair
            task, when = self.task(given["id"]), given["date"]
            if "due" not in task and "deadline" not in task:
                return
            if "due" not in task:
                when = when[:10]
            elif iso(when):
                when += task["due"]["date"][10:]
            if not moment(when):
                raise bad_date()
            fields = self.date_fields({"duration": length} if length else {})
            if due := task.get("due"):
                if when[:10] > due.get("until", when):
                    raise invalid(f"The task recurs until {due['until']} only: choose a day up to then, or change its dueString with replaceRecurrence")
                if "recurring" in due and recurrence(due["recurring"])[0].weeks > 1:
                    # The weeks go on being counted from the day it was moved from.
                    usual = due.pop("counts_from", due["date"][:10])
                    due |= {"counts_from": usual} if usual != when[:10] else {}
                due["date"] = when
            else:
                task["deadline"] = when
            self.put(task, fields)
            changed.append(task)

        _, failures = self.batch(list(zip(tasks, lasting, strict=True)), reschedule, lambda pair: pair[0]["id"])
        return {"tasks": [self.show_task(task) for task in changed], "rescheduledTaskIds": [task["id"] for task in changed], "failures": failures}

    @tool
    def find_tasks(self, limit, searchText=None, projectId=None, sectionId=None, parentId=None, responsibleUser=None, responsibleUserFiltering=None, cursor=None, filter=None, filterIdOrName=None, labels=None, labelsOperator=None):  # noqa: A002
        query = filter if filter and filter.strip() else None
        if query and filterIdOrName:
            raise Fail("The `filter` and `filterIdOrName` parameters cannot be used together. Provide only one.")
        if filterIdOrName:
            raise Fail(f'Filter "{filterIdOrName.strip()}" not found.' if filterIdOrName.strip() else "Filter reference cannot be empty")
        tests = [self.has_labels(labels, labelsOperator), self.meant_for(self.wanted(responsibleUser), responsibleUserFiltering)]
        if query:
            if len(query) > 1024:
                raise bad_query()
            ids = self.filtered(query)
            tests.append(lambda task: task["id"] in ids)
        if projectId:
            project = self.project(projectId)["id"]
            tests.append(lambda task: task["project"] == project)
        for key, value, known in (("section", sectionId, self.sections), ("parent", parentId, self.tasks)):
            if value:
                if value not in known:
                    raise missing("Section not found" if key == "section" else "Task not found")
                tests.append(lambda task, key=key, value=value: task.get(key) == value)
        if searchText:
            tests.append(self.has_words(searchText))
        return self.show_tasks(self.page([task for task in self.active() if all(test(task) for test in tests)], limit, cursor))

    @tool
    def find_tasks_by_date(self, daysCount, limit, startDate=None, overdueOption=None, cursor=None, responsibleUser=None, responsibleUserFiltering=None, labels=None, labelsOperator=None):
        args = {
            "startDate": startDate, "overdueOption": overdueOption, "daysCount": daysCount, "limit": limit, "cursor": cursor, "responsibleUser": responsibleUser,
            "responsibleUserFiltering": responsibleUserFiltering, "labels": labels, "labelsOperator": labelsOperator,
        }
        overdue, today = overdueOption == "overdue-only", self.today.isoformat()
        if startDate is None and not overdue:
            args = {key: value for key, value in args.items() if key != "startDate"} | {"startDate": "today"}
        start = self.today if args.get("startDate") in ("today", None) else iso(startDate)
        if not start:
            raise bad_date()
        try:
            end = (start + timedelta(daysCount)).isoformat()
        except OverflowError as error:
            raise bad_date() from error
        late = overdue or args["startDate"] == "today" and overdueOption != "exclude-overdue"
        tests = [self.has_labels(labels, labelsOperator), self.meant_for(self.wanted(responsibleUser), responsibleUserFiltering)]

        def when(task: dict) -> str:
            return task["due"]["date"] if "due" in task else task.get("deadline", "")

        found = [
            task for task in self.active()
            if when(task) and (late and when(task)[:10] < today or not overdue and start.isoformat() <= when(task)[:10] < end) and all(test(task) for test in tests)
        ]
        found.sort(key=lambda task: (when(task), task.get("priority", "p4"), task.get("deadline", "9999-12-31"), task["added"]))
        return self.show_tasks(self.page(found, limit, cursor), appliedFilters=args)

    @tool
    def find_completed_tasks(self, getBy, limit, since=None, until=None, projectId=None, sectionId=None, parentId=None, responsibleUser=None, cursor=None, labels=None, labelsOperator=None):
        if cursor and cursor.strip() not in ("", "0") and not (since and until):
            raise Fail("Cursor pagination requires explicit since and until: those in the previous page's appliedFilters.")

        def day_of(end: date | datetime) -> date:
            return instant(end).astimezone(self.zone).date() if isinstance(end, datetime) else end

        def instant(end: date | datetime) -> datetime:
            """The time an end says, or the start of its day."""
            end = end if isinstance(end, datetime) else datetime(end.year, end.month, end.day)
            return (end if end.tzinfo else end.replace(tzinfo=self.zone)).astimezone(UTC)

        notes, most = [], 42 if getBy == "due" else 92
        first, last = moment_of(since) if since else None, moment_of(until) if until else None
        try:
            last = last or (day_of(first) + timedelta(6) if first else self.today)
            first = first or day_of(last) - timedelta(6)
            earliest = day_of(last) - timedelta(most - 1)
            if day_of(first) < earliest:
                notes.append(
                    f'getBy "{getBy}" covers at most {most} days, so only those from since "{earliest}" were searched. For earlier tasks, call again with '
                    f'since "{first.isoformat()}", until "{earliest - timedelta(1)}" and no cursor.')
                first = earliest
            begin, end = instant(first), instant(last) if isinstance(last, datetime) else instant(last + timedelta(1)) - timedelta(microseconds=1)
        except (ValueError, OverflowError) as error:  # before the year 1 or after 9999
            raise bad_date() from error
        notes.append("Completions of recurring tasks that are still active are not in this list, and the activity log, which reports them, is not available here: tell the user so.")
        args = {
            "getBy": getBy, "since": first.isoformat(), "until": last.isoformat(), "projectId": projectId, "sectionId": sectionId, "parentId": parentId,
            "responsibleUser": responsibleUser, "limit": limit, "cursor": cursor, "labels": labels, "labelsOperator": labelsOperator,
        }
        person = self.wanted(responsibleUser)
        tests = [self.has_labels(labels, labelsOperator), lambda task: not person or task.get("assignee") == person["id"]]
        if projectId:
            project = self.project(projectId)["id"]
            tests.append(lambda task: task["project"] == project)
        if sectionId and sectionId not in self.sections or parentId and parentId not in self.tasks:
            raise missing()
        tests.append(lambda task: (not sectionId or task.get("section") == sectionId) and (not parentId or task.get("parent") == parentId))

        def when(task: dict) -> datetime | None:
            if getBy == "completion":
                return datetime.strptime(task["completed"], STAMP).replace(tzinfo=UTC)
            return datetime.fromisoformat(task["due"]["date"]).replace(tzinfo=self.zone).astimezone(UTC) if "due" in task else None

        found = [task for task in self.state["tasks"] if "completed" in task and (at := when(task)) and begin <= at <= end and all(test(task) for test in tests)]
        found.sort(key=when, reverse=True)
        return self.show_tasks(self.page(found, limit, cursor), notes=notes, appliedFilters=args)

    # ------------------------------------------------------------------------------------------------
    # Projects, sections and labels.

    def spare_project(self, outcome: str) -> None:
        most = PROJECTS[self.state["user"]["plan"]]
        if sum(not project.get("archived") and project is not self.inbox for project in self.state["projects"]) >= most:
            raise Fail(
                f"Your account has reached its limit of {most} active personal projects. {outcome} Archive or delete a personal project, or upgrade to a plan with a higher limit, then retry.")

    @tool
    def add_projects(self, projects):
        def add(given: dict) -> dict:
            self.spare_project("This project was not created.")
            parent = self.open_project(given["parentId"]) if given.get("parentId") else None
            if parent is self.inbox:
                raise invalid("The Inbox cannot have sub-projects")
            project = self.add("projects", {
                "name": self.checked("project", given["name"]), "description": self.checked("description", given.get("description")), "color": given.get("color"),
                "favorite": given.get("isFavorite"), "view": given.get("viewStyle"), "parent": parent and parent["id"],
            })
            return self.show_project(project)

        return self.counted("projects", projects, *self.batch(projects, add, lambda given: given["name"]))

    @tool
    def update_projects(self, projects):
        def update(given: dict) -> dict:
            project = self.open_project(given["id"])
            if project is self.inbox and "name" in given:
                raise invalid("The Inbox cannot be renamed")
            changes = {ours: given[theirs] for theirs, ours in (("isFavorite", "favorite"), ("viewStyle", "view"), ("color", "color")) if theirs in given}
            changes |= {key: self.checked(kind, given[key]) for key, kind in (("name", "project"), ("description", "description")) if key in given}
            self.put(project, changes)
            return self.show_project(project)

        wanted = [given for given in projects if set(given) - {"id"}]
        shown, failures = self.batch(wanted, update, lambda given: given["id"])
        counts = {"updateCount": len(shown), "skippedCount": len(projects) - len(wanted), "failureCount": len(failures)}
        return {"projects": shown, "updatedProjectIds": [project["id"] for project in shown], "failures": failures, "appliedOperations": counts}

    @tool
    def find_projects(self, limit, searchText=None, cursor=None, archivedStatus="active"):
        rows = sorted(self.state["projects"], key=lambda project: project.get("archived", False))
        rows = [project for project in rows if archivedStatus == "all" or project.get("archived", False) == (archivedStatus == "archived")]
        if searchText:
            wanted = unstarred(searchText)
            rows = [project for project in rows if wanted in fold(project["name"])]
        every = bool(searchText) or archivedStatus == "all"
        page = self.page(rows, len(rows) + 1 if every else limit, None if every else cursor)
        return {"projects": [self.show_project(project) for project in page.pop("items")], **page}

    @tool
    def project_management(self, action, projectId):
        project = self.project(projectId)
        if project is self.inbox:
            raise invalid("The Inbox cannot be archived")
        if action == "archive":
            for one in self.under("projects", project["id"]):
                one["archived"] = True
        elif project.get("archived"):
            self.spare_project("This project was not unarchived.")
            self.put(project, {"archived": None, "parent": None})
            self.state["projects"].remove(project)
            self.state["projects"].append(project)
        return {"project": self.show_project(project), "success": True}

    @tool
    def add_sections(self, sections):
        def add(given: dict) -> dict:
            project = self.open_project(given["projectId"])["id"]
            if sum(section["project"] == project for section in self.state["sections"]) >= SECTIONS:
                raise Fail("Maximum number of sections per project limit reached", 403, 0, "MAX_SECTIONS_LIMIT_REACHED")
            section = self.add("sections", {"project": project, "name": self.checked("section", given["name"]), "description": self.checked("description", given.get("description"))})
            return self.show_section(section) | {"projectId": project}

        return self.counted("sections", sections, *self.batch(sections, add, lambda given: given["name"]))

    @tool
    def find_sections(self, projectId, searchText=None, archivedStatus="active"):
        project = self.project(projectId)["id"]
        rows = [section for section in self.state["sections"] if section["project"] == project and archivedStatus != "archived"]
        wanted = unstarred(searchText or "")
        return {"sections": [self.show_section(section) | {"isArchived": False} for section in rows if wanted in fold(section["name"])]}

    @tool
    def add_labels(self, labels):
        def add(given: dict) -> dict:
            name = self.checked("label", given["name"])
            if any(fold(label["name"]) == fold(name) for label in self.state["labels"]):
                raise invalid(f'A label named "{name}" already exists')
            if len(self.state["labels"]) >= LABELS:
                raise Fail("Maximum number of labels exceeded", 403, 0, "LIMITS_REACHED")
            return self.show_label(self.add("labels", {"name": name, "color": given.get("color"), "favorite": given.get("isFavorite")}))

        return self.counted("labels", labels, *self.batch(labels, add, lambda given: given["name"]))

    @tool
    def find_labels(self, limit, searchText=None, cursor=None):
        rows, own = self.state["labels"], {label["name"] for label in self.state["labels"]}
        if searchText:
            wanted, limit, cursor = unstarred(searchText), len(rows) + 1, None
            rows = [label for label in rows if wanted in fold(label["name"])]
        page = self.page(rows, limit, cursor)
        shared = sorted({name for task in self.active() for name in task.get("labels", [])} - own)
        return {"labels": [self.show_label(label) for label in page.pop("items")], **page, "sharedLabels": None if cursor else shared}

    # ------------------------------------------------------------------------------------------------
    # Comments, and what holds for everything.

    @tool
    def add_comments(self, comments):
        def prepare(given: dict) -> dict:
            task, project = given.get("taskId"), given.get("projectId")
            if not task and not project:
                raise Fail("Either taskId or projectId must be provided.")
            if task and project:
                raise Fail("Cannot provide both taskId and projectId. Choose one.")
            on = {"task": self.task(task)["id"]} if task else {"project": self.open_project(project)["id"]}
            members = self.projects[self.tasks[task]["project"] if task else on["project"]].get("members", [self.me])
            if "notifyUsers" in given:
                told = [] if [name.strip().lower() for name in given["notifyUsers"]] == ["none"] else [self.told(name, members) for name in given["notifyUsers"]]
            elif before := [comment for comment in self.state["comments"] if on.items() <= comment.items()]:
                last = max(before, key=lambda comment: comment["posted"])
                told = [*last.get("notified", []), last["by"]]
            else:
                told = [self.tasks[task].get(key) for key in ("assignee", "assigned_by", "added_by")] if task else []
            if "notifyUsers" not in given:
                told = [key for key in told if key in members and key != self.me]
            told = list(dict.fromkeys(told))
            return on | {"content": self.checked("comment", given["content"]), "posted": self.stamp(), "by": self.me, "notified": told}

        # Who is told by default is settled for all of them before any is posted.
        ready, failures = self.batch(comments, prepare, lambda given: given["content"])
        shown = [self.show_comment(self.add("comments", comment)) for comment in ready]
        return self.counted("comments", comments, shown, failures, addedCommentIds=[comment["id"] for comment in shown])

    def told(self, name: str, members: list[str]) -> str:
        """The id of someone a comment is to be told to."""
        if not (person := self.person(name)):
            raise Fail(f'Could not find user(s): "{name}". Make sure they are collaborators on a shared project.')
        if person["id"] not in members:
            raise invalid("Only people who share the project can be notified")
        return person["id"]

    @tool
    def find_comments(self, taskId=None, projectId=None, commentId=None, cursor=None, limit=10):
        given = [(kind, value.strip()) for kind, value in (("comment", commentId), ("task", taskId), ("project", projectId)) if value and value.strip()]
        if not given:
            raise Fail(
                "Provide exactly one of taskId, projectId or commentId: comments cannot be listed across the whole account. For a task or project you know by name, get its ID with "
                "find-tasks or find-projects first.")
        if len(given) > 1:
            raise Fail("Cannot provide multiple search parameters. Choose one of: taskId, projectId, or commentId.")
        kind, key = given[0]
        if kind == "comment":
            if key not in self.comments:
                raise missing("Comment not found")
            return {"comments": [self.show_comment(self.comments[key])], "searchType": "single", "searchId": key, "hasMore": False}
        inbox = kind == "project" and key.lower() == "inbox"
        on = self.inbox["id"] if inbox else key
        if not inbox:
            kind = "task" if key in self.tasks else "project" if key in self.projects else None
        if not kind:
            raise Fail(f"No task or project the user can see has the ID {key}.", whole=True)
        page = self.page([comment for comment in self.state["comments"] if comment.get(kind) == on], limit, cursor)
        return {"comments": [self.show_comment(comment) for comment in page.pop("items")], "searchType": kind, "searchId": key, **page}

    @tool
    def delete_object(self, type, id):  # noqa: A002
        kinds = {"project": "projects", "section": "sections", "task": "tasks", "comment": "comments", "label": "labels"}
        if type == "project" and self.project(id) is self.inbox:
            raise invalid("The Inbox cannot be deleted")
        if id not in getattr(self, kinds[type]):
            raise missing(f"{type.capitalize()} not found")
        if type == "label":
            name = self.labels[id]["name"]
            for task in self.state["tasks"]:
                self.put(task, {"labels": [label for label in task.get("labels", []) if fold(label) != fold(name)]})
        gone = {one["id"] for one in self.under(kinds[type], id)} if type in ("project", "task") else {id}
        gone |= {section["id"] for section in self.state["sections"] if section["project"] in gone}
        for task in [task for task in self.state["tasks"] if {task["project"], task.get("section")} & gone]:
            gone.add(task["id"])
        for kind in kinds.values():
            self.state[kind] = [one for one in self.state[kind] if one["id"] not in gone and not (kind == "comments" and {one.get("task"), one.get("project")} & gone)]
        self.state["occurrences"] = [one for one in self.state["occurrences"] if one["task"] not in gone]
        return {"deletedEntity": {"type": type, "id": id}, "success": True}

    @tool
    def user_info(self):
        user, local = self.state["user"], self.now.astimezone(self.zone)
        monday = self.today - timedelta(self.today.weekday())
        done = [one["completed"] for one in [*self.state["tasks"], *self.state["occurrences"]] if "completed" in one]
        return {
            "type": "user_info", "userId": user["id"], "fullName": user["name"], "timezone": user["timezone"], "currentLocalTime": local.isoformat(timespec="seconds"),
            "startDay": 1, "startDayName": "Monday", "weekStartDate": monday.isoformat(), "weekEndDate": (monday + timedelta(6)).isoformat(),
            "currentWeekNumber": self.today.isocalendar().week, "completedToday": sum(self.local(stamp) == self.today for stamp in done),
            "dailyGoal": user.get("daily_goal", 5), "weeklyGoal": user.get("weekly_goal", 25), "email": user["email"], "plan": PLANS[user["plan"]],
        }

    @tool
    def find_project_collaborators(self, projectId=None, searchTerm=None):
        project = self.project(projectId) if projectId else None
        info = project and {"id": project["id"], "name": project["name"], "isShared": "members" in project}
        if project and "members" not in project:
            return {"collaborators": [], "projectInfo": info}
        people = [self.people[key] for key in project["members"]] if project else self.everyone()
        term = (searchTerm or "").strip()
        found = [person for person in people if fold(term) in fold(person["name"]) or term.lower() in person["email"].lower()]
        return {"collaborators": [{key: person[key] for key in ("id", "name", "email")} for person in found], "projectInfo": info, "totalAvailable": len(people)}
