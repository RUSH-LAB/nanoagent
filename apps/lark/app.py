"""Lark (Feishu): one company's chats, people and calendars, through Lark's own connector, lark-openapi-mcp.

The tools (connector.json, 24 of its about 1,400) are those of https://github.com/larksuite/lark-openapi-mcp v0.5.1, commit 2192035
(MIT, see LICENSE), their names in its snake case, which MCP-Persona uses too. connector.json is written from its zod schemas as the MCP
SDK lists them. An answer is the ``data`` Lark's API gives, as JSON; a failure is {code, msg}, with Lark's code and words, after which
what to do instead is ours.

As in the connector, ``useUAT`` true acts for the person signed in, and false, or none, for the app, a bot. The bot sends all messages, reads
the chats and makes the groups; it is in every group of the data. The calendars are the person's: the bot has none here, so the
calendar tools want ``useUAT`` true, all but calendar_v4_freebusy_list. calendar_v4_calendar_primary shows who the person is.

What Lark does follows its API pages (open.larksuite.com/document/server-docs/..., read on 2026-12-25):

  * a text message is {"text"}, with <at user_id="ou_...">Name</at> to mention someone, or user_id="all", at most 150 KB; a post is
    {"en_us" or "zh_cn": {"title", "content": [[{"tag"}]]}}, at most 30 KB (im-v1/message/create, message-content-description/create_json); it
    comes back without the language, a mention as @_user_1 with who that is in ``mentions`` (message-content-description/message_content);
  * messages are listed oldest first, 20 to a page and at most 50 (im-v1/message/list); a uuid sends once (im-v1/message/create);
  * writing to a person opens the bot's private chat with them; the lists of groups leave these out (group/chat/list);
  * a new group belongs to the bot unless ``owner_id`` is given; a public one needs a name of two characters (group/chat/create);
  * a group is found by the words of its name and its members' names; no words, or more than 64 characters, find none (group/chat/search);
  * someone outside a group sees its name only (group/chat/get), not its members, and adds none (group/chat-member/get and create);
  * whoever may write on a calendar makes events there and invites (calendar-v4/calendar-event/create); on the calendar of someone invited, an event may be changed
    with can_modify_event, invitees be added with that or can_invite_others, and be seen unless it is none, the default
    (calendar-event/patch, calendar-event-attendee/create and list); only the organizer deletes the event and takes invitees off it;
  * a time has a ``date`` (a whole day) or a ``timestamp`` in seconds, whose time zone is Asia/Shanghai unless given (calendar-event/create);
  * an event gets a Lark video meeting with its first invitee, unless ``vchat`` says otherwise (calendar-event/create);
  * calendar_v4_calendarEvent_list takes a page_size of 50 to 1000, and gives a range from ``start_time`` to ``end_time`` once, without pages (calendar-event/list);
  * calendar_v4_calendarEvent_search looks at the event's title, and without a range only at the past month (calendar-event/search);
  * calendar_v4_freebusy_list spans at most 90 days (calendar-v4/freebusy/list).

What none of these settles, and the choice made here:

  * now is midnight at the start of the run's date in the company's ``timezone``; a whole day is one there too, and its end is its last day;
  * events are in order of start, those found by words best match first; a range holds what overlaps it; one cut short says has_more;
  * an event the person has not accepted is ``tentative``, and one declined is in no list, but can still be read and replied to; a new time asks nobody again;
  * busy are the events a person organizes or is invited to and has not declined, each with its own times, also where they overlap;
  * who organizes an event is its first attendee, unless a shared calendar does;
  * anyone can be mentioned; a private chat is with one person, the bot being no member;
  * refused, though Lark may answer it as done: inviting or adding someone who is there already, a change that changes nothing, a uuid used before;
  * refused by name: repeating events, rooms, groups as invitees, attachments, colours, threads, messages of other types and sync tokens;
  * left out of answers: avatars, tenant_key, app_link, create_time of events, departments, and each person's status.

The data file, whose ids are numbers from 1 on, no two of a kind the same; the agent sees long ids, as Lark's, made of them:

  * ``timezone``: the company's, as Asia/Shanghai; ``me``: the id of the person signed in; ``app``: the bot's name;
  * ``people``: {id, name}, maybe ``en_name``, ``email``, ``mobile`` (+8613800138000), ``job_title``, ``city``, ``country`` (CN), ``employee_no`` and ``manager``, an id.
    No tool finds a person by name but through a group they are in, or its members;
  * ``chats``, the groups, oldest first: {id, name, members, messages}, ``members`` people's ids, maybe ``description``, ``owner``, a member (else the bot
    is), and ``public``: true. ``direct``, the bot's private chats: {id, person, messages}, their ids not a group's;
  * a message: {id, at, from, text}, ``at`` the company's time, as 2026-12-21T09:14:05, ``from`` a person's id or "app", in order; maybe ``reply_to``, an earlier message of
    the chat. A mention in ``text`` is <at user_id="3"></at>, with a person's id or all. ``post`` instead of ``text`` is {title, content}, as Lark's but
    for {"tag": "at", "user": 3};
  * ``calendars``, the shared ones the person sees beside their own: {id, name, role}, ``role`` owner, writer or reader, maybe ``description``;
  * ``events``, also those of others, whose times are then busy: {id, summary, start, end, invitees}, with ``organizer``, a person's id, or ``calendar``, a shared one's.
    ``start`` and ``end`` are 2026-12-28T09:00, or 2026-12-28 for whole days, the last included. ``invitees``: {person or email, reply},
    ``reply`` needs_action, accept, tentative or decline, maybe ``optional``: true. Maybe ``timezone`` (else the company's), ``description``, ``location`` {name, address},
    ``visibility``, ``attendee_ability``, ``free_busy_status``, ``reminders`` (minutes before), and ``meeting``: vc, no_meeting or a link.

What calls add or change has the same form, with ``uuid`` or ``idempotency_key`` when the call gave one.
"""

import json
import re
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from hashlib import sha256
from zoneinfo import ZoneInfo, available_timezones

from apps import App, ToolError, hits, problem

ZONES = available_timezones()
LATEST = 16725225600  # the last second an event may have
DAY = timedelta(days=1)
KINDS = ("open_id", "union_id", "user_id")
LANGUAGES = ("zh_cn", "en_us")
STYLES = ["bold", "underline", "lineThrough", "italic"]
AT = re.compile(r'<at user_id="([^"<>]*)">[^<>]*</at>')
EMAIL = r"[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+"
REPLIES = ["needs_action", "accept", "tentative", "decline"]
# Lark's codes and words.
BAD_CONTACT, BAD_MESSAGE = (40001, "invalid parameter"), (230001, "Your request contains an invalid request parameter.")
BAD_CHAT, BAD_CALENDAR = (232001, BAD_MESSAGE[1]), (190002, "invalid parameters in request")
NO_ACCESS, NO_EVENT = (191002, "no calendar access_role"), (193001, "event not found")
NO_RIGHT, NO_ATTENDEE = (193002, "no permission to operate event"), (194000, "attendee not found")
NO_CHAT, OUTSIDE = (232006, "Your request specifies a chat_id which is invalid."), (232011, "Operator can NOT be out of the chat.")

TEXT, YES, NUMBER = {"type": "string"}, {"type": "boolean", "enum": [True]}, {"type": "integer", "minimum": 1}
FILLED = TEXT | {"pattern": r"\S"}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


STYLE = many({"enum": STYLES})
NODES = {
    "text": shape({"tag": TEXT, "text": TEXT}, style=STYLE), "a": shape({"tag": TEXT, "text": TEXT, "href": TEXT | {"pattern": r"^(https?://|mailto:)\S+$"}}, style=STYLE),
    "at": shape({"tag": TEXT, "user": {"type": ["integer", "string"]}}, style=STYLE), "hr": shape({"tag": TEXT}),
}
POST = shape({"title": TEXT, "content": many(many({"type": "object"}))})
MESSAGES = many(shape(
    {"id": NUMBER, "at": TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}, "from": {"type": ["integer", "string"]}},
    text=FILLED, post=POST, reply_to=NUMBER, uuid=TEXT,
))
TIME = TEXT | {"pattern": r"^[0-9]{4}-[0-9]{2}-[0-9]{2}(T[0-9]{2}:[0-9]{2}(:[0-9]{2})?([+\-][0-9]{2}:[0-9]{2})?)?$"}
# What an event may have as Lark's API gives and takes it, and the values of an event without it.
CHOICES = {"visibility": ["default", "public", "private"], "attendee_ability": ["none", "can_see_others", "can_invite_others", "can_modify_event"], "free_busy_status": ["busy", "free"]}
DATA = shape({
    "timezone": TEXT, "me": NUMBER, "app": FILLED,
    "people": many(shape(
        {"id": NUMBER, "name": FILLED}, en_name=FILLED, email=TEXT | {"pattern": f"^{EMAIL}$"}, mobile=TEXT | {"pattern": "^[+][0-9]{6,15}$"},
        job_title=FILLED, city=FILLED, country=TEXT | {"pattern": "^[A-Z]{2}$"}, employee_no=FILLED, manager=NUMBER,
    )),
    "chats": many(shape({"id": NUMBER, "name": FILLED, "members": many(NUMBER), "messages": MESSAGES}, description=TEXT, owner=NUMBER, public=YES, uuid=TEXT)),
    "direct": many(shape({"id": NUMBER, "person": NUMBER, "messages": MESSAGES})),
    "calendars": many(shape({"id": NUMBER, "name": FILLED, "role": {"enum": ["owner", "writer", "reader"]}}, description=TEXT)),
    "events": many(shape(
        {"id": NUMBER, "summary": TEXT | {"maxLength": 1000}, "start": TIME, "end": TIME, "invitees": many(shape({"reply": {"enum": REPLIES}}, person=NUMBER, email=TEXT | {"pattern": f"^{EMAIL}$"}, optional=YES))},
        organizer=NUMBER, calendar=NUMBER, timezone=TEXT, description=TEXT | {"maxLength": 40960},
        location={"type": "object", "properties": {"name": FILLED | {"maxLength": 512}, "address": FILLED | {"maxLength": 255}}, "additionalProperties": False},
        reminders=many({"type": "integer", "minimum": -20160, "maximum": 20160}), meeting=TEXT | {"pattern": r"^(vc|no_meeting|https?://\S{1,1990})$"}, idempotency_key=TEXT,
        **{key: {"enum": values} for key, values in CHOICES.items()},
    )),
})


def said(value: dict) -> str:
    """An answer as JavaScript writes it."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def refuse(error: tuple[int, str], hint: str) -> ToolError:
    code, words = error
    return ToolError(said({"code": code, "msg": f"{words}{'' if words[-1] == '.' else '.'} {hint}"}))


def digest(*parts: object) -> str:
    return sha256(json.dumps(["lark", *parts]).encode()).hexdigest()


def person_id(number: int, kind: str = "open_id") -> str:
    return {"open_id": "ou_", "union_id": "on_", "user_id": ""}[kind] + digest(kind, number)[:8 if kind == "user_id" else 32]


def chat_id(chat: dict) -> str:
    return "oc_" + digest("chat", chat["id"])[:32]


def message_id(number: int) -> str:
    return "om_" + digest("message", number)[:32]


def calendar_id(kind: str, number: int) -> str:
    """Of a ``person``'s own calendar, or a ``shared`` one."""
    return f"feishu.cn_{digest(kind, number)[:22]}@group.calendar.feishu.cn"


def event_id(event: dict) -> str:
    code = digest("event", event["id"])
    return "-".join((code[:8], code[8:12], code[12:16], code[16:20], code[20:32])) + "_0"


def attendee_id(event: dict, invitee: dict) -> str:
    kind = "user" if "person" in invitee else "third_party"
    return f"{kind}_{int(digest(event['id'], invitee.get('person'), invitee.get('email'))[:15], 16)}"


def only(given: dict, where: str, error: tuple[int, str], *known: str, **harmless: object) -> None:
    """Refuses by name what is given but not supported; ``harmless`` are the values that ask for nothing."""
    for key, value in given.items():
        if key not in known and not (key in harmless and harmless[key] == value):
            raise refuse(error, f"{where}.{key} is not supported here: leave it out")


def seconds(text: str, name: str, error: tuple[int, str]) -> int:
    if not re.fullmatch("[0-9]{1,11}", text) or not 1 <= int(text) <= LATEST:
        raise refuse(error, f"{name} must be a Unix timestamp in seconds, such as 1767225600, not in milliseconds")
    return int(text)


def zone_of(name: str) -> ZoneInfo:
    if name not in ZONES:
        raise refuse(BAD_CALENDAR, f"{name!r:.80} is no IANA time zone: write one as Asia/Shanghai")
    return ZoneInfo(name)


def day(text: str) -> date:
    try:
        if re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", text) and 1970 <= (found := date.fromisoformat(text)).year < 2500:
            return found
    except ValueError:
        pass
    raise refuse(BAD_CALENDAR, f"{text!r:.80} is no date: write it as 2026-12-28")


def paged(items: list, key: Callable[[object], object], what: list, params: dict, error: tuple[int, str], default: int, most: int, least: int = 1) -> tuple[list, dict]:
    """A page of ``items`` and what tells of the next. A token names the last item shown and what was asked for, so that new items neither repeat nor lose one."""
    size, token = params.get("page_size", default), params.get("page_token")
    if isinstance(size, float) and not size.is_integer() or not least <= size <= most:
        raise refuse(error, f"page_size must be a whole number from {least} to {most}")
    start = 0
    if token:
        start = next((at + 1 for at, item in enumerate(items) if digest(what, key(item)) == token), 0)
        if not start:
            raise refuse(error, "This page_token is not of this list: give it with the arguments it came from, or leave it out to begin again")
    page = items[start:start + int(size)]
    more = start + len(page) < len(items)
    return page, {"has_more": more, "page_token": digest(what, key(page[-1])) if more else ""}


class Lark(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)

        def need(right: object, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        def unique(values: list, what: str) -> None:
            need(len(set(values)) == len(values), f"two {what} are the same")

        state = self.state
        need(state["timezone"] in ZONES, f"timezone: {state['timezone']!r} is no IANA time zone")
        self.zone = ZoneInfo(state["timezone"])
        self.now = datetime.combine(self.today, time(), self.zone).timestamp()
        self.people, self.groups, self.calendars = ({item["id"]: item for item in state[key]} for key in ("people", "chats", "calendars"))
        self.chats = {chat_id(chat): chat for chat in (*state["chats"], *state["direct"])}
        self.events = {event_id(event): event for event in state["events"]}
        self.known = {(kind, person_id(number, kind)): number for number in self.people for kind in KINDS}
        messages = [message for chat in self.chats.values() for message in chat["messages"]]
        for items, what in ((state["people"], "people's ids"), ([*state["chats"], *state["direct"]], "chats' ids"), (messages, "messages' ids"), (state["calendars"], "calendars' ids"), (state["events"], "events' ids")):
            unique([item["id"] for item in items], what)
        for key in ("email", "mobile", "employee_no"):
            unique([person[key].casefold() for person in state["people"] if key in person], f"people's {key}")
        unique([message["uuid"] for message in messages if "uuid" in message], "messages' uuid")
        unique([chat["uuid"] for chat in state["chats"] if "uuid" in chat], "chats' uuid")
        unique([event["idempotency_key"] for event in state["events"] if "idempotency_key" in event], "events' idempotency_key")
        unique([chat["person"] for chat in state["direct"]], "people in direct")

        need(state["me"] in self.people, "me must be the id of one of the people")
        for person in state["people"]:
            need(person.get("manager", state["me"]) in self.people and person.get("manager") != person["id"], f"person {person['id']}: manager must be the id of another person")
        for chat in state["chats"]:
            unique(chat["members"], f"members of chat {chat['id']}")
            need(set(chat["members"]) <= set(self.people) and ("owner" not in chat or chat["owner"] in chat["members"]), f"chat {chat['id']}: members are people's ids, and owner is one of them")
            need(not chat.get("public") or len(chat["name"]) > 1, f"chat {chat['id']}: a public group's name has at least two characters")
        for chat in state["direct"]:
            need(chat["person"] in self.people, f"chat {chat['id']}: person must be the id of one of the people")
        for chat in self.chats.values():
            self.check_messages(chat, need)
        for event in state["events"]:
            self.check_event(event, need, unique)
        # The highest number in use when the data was loaded: new_number() goes on from it, so that no id is used twice.
        if not hasattr(self, "base"):
            self.base = max(item["id"] for item in (*state["people"], *self.chats.values(), *messages, *state["events"]))

    def check_messages(self, chat: dict, need: Callable) -> None:
        writers, last, before = {"app", *(self.people if "members" in chat else [chat["person"]])}, 0.0, [0]
        for message in chat["messages"]:
            where = f"message {message['id']}"
            try:
                at = datetime.fromisoformat(message["at"]).replace(tzinfo=self.zone).timestamp()
            except (ValueError, OverflowError) as error:
                raise ValueError(f"{where}: at: {error}") from error
            need(last <= at <= self.now and message["id"] > before[-1], f"{where} is not in order of id and time in its chat, or is after the start of the run's date")
            need(message["from"] in writers, f"{where}: from is a person's id, in a private chat its person's, or app")
            need("reply_to" not in message or message["reply_to"] in before, f"{where}: reply_to must be an earlier message of the chat")
            need(("text" in message) != ("post" in message), f"{where} needs a text or a post")
            if "text" in message:
                named = AT.findall(message["text"])
                need("<at " not in AT.sub("", message["text"]), f"{where}: a mention is written <at user_id=\"3\"></at>")
            else:
                nodes = [node for paragraph in message["post"]["content"] for node in paragraph]
                for node in nodes:
                    need(isinstance(tag := node.get("tag"), str) and tag in NODES, f"{where}: a post's tags are {', '.join(NODES)}")
                    need(not (wrong := problem(NODES[tag], node, f"{where}: {tag}", {})), wrong)
                need(nodes, f"{where}: an empty post")
                named = [str(node["user"]) for node in nodes if node["tag"] == "at"]
            need(set(named) <= {"all", *map(str, self.people)}, f"{where} mentions who is not one of the people, or all")
            last = at
            before.append(message["id"])

    def check_event(self, event: dict, need: Callable, unique: Callable) -> None:
        where, invitees = f"event {event['id']}", event["invitees"]
        need(("organizer" in event) != ("calendar" in event) and event.get("organizer", self.state["me"]) in self.people, f"{where} needs an organizer, one of the people, or a calendar")
        need("calendar" not in event or event["calendar"] in self.calendars, f"{where}: calendar must be the id of one of the calendars")
        need(event.get("timezone", "UTC") in ZONES, f"{where}: no such IANA time zone")
        need(len(event["start"]) > 10 or len(event["end"]) == 10, f"{where}: start and end are both dates, or both have an hour")
        need(event.get("location") != {}, f"{where}: location needs a name or an address")
        try:
            start, end = self.span(event)
            exact = len(event["start"]) == 10 or all(self.kept(at, self.zone_in(event)) == datetime.fromisoformat(event[key]).isoformat() for key, at in (("start", start), ("end", end)))
        except (ValueError, OverflowError) as error:
            raise ValueError(f"{where}: {error}") from error
        need(exact, f"{where}: its time zone has no such time, or it needs no offset")
        need(0 < start < end <= LATEST, f"{where} ends before it starts, or is outside the years Lark takes")
        need(all(("person" in invitee) != ("email" in invitee) for invitee in invitees), f"{where}: an invitee is a person or an email")
        unique([invitee.get("person", invitee.get("email", "").casefold()) for invitee in invitees], f"invitees of {where}")
        people = {invitee["person"] for invitee in invitees if "person" in invitee}
        need(people <= set(self.people) - {event.get("organizer")}, f"{where}: invitees are people's ids, without the organizer")
        need(not {invitee.get("email", "").casefold() for invitee in invitees} & {person["email"].casefold() for person in self.people.values() if "email" in person}, f"{where}: an invitee by email is one of the people: give the id")

    # ------------------------------------------------------------------------------------------------
    # Times.

    def zone_in(self, event: dict) -> ZoneInfo:
        return ZoneInfo(event.get("timezone", self.state["timezone"]))

    def span(self, event: dict, days: ZoneInfo | None = None) -> tuple[int, int]:
        """When the event starts and ends, in seconds; whole days as they are in the company's time zone, or in ``days``."""
        if len(event["start"]) == 10:
            first, last = date.fromisoformat(event["start"]), date.fromisoformat(event["end"]) + DAY
            return tuple(int(datetime.combine(at, time(), days or self.zone).timestamp()) for at in (first, last))
        found = [datetime.fromisoformat(event[key]) for key in ("start", "end")]
        return tuple(int((at if at.tzinfo else at.replace(tzinfo=self.zone_in(event))).timestamp()) for at in found)

    @staticmethod
    def kept(at: int, zone: ZoneInfo) -> str:
        """A moment as the data has it: with its offset only in the hour that comes twice, the second time."""
        local = datetime.fromtimestamp(at, zone)
        return (local if local.fold else local.replace(tzinfo=None)).isoformat()

    def times(self, start: dict, end: dict) -> dict:
        """An event's start, end and time zone, from the two times a call gives."""
        for name, given in (("start_time", start), ("end_time", end)):
            if ("date" in given) == ("timestamp" in given):
                raise refuse(BAD_CALENDAR, f"{name} needs a date for a whole day, or a timestamp, not both")
        zones = [given.get("timezone", "Asia/Shanghai") for given in (start, end)]
        zone = zone_of(zones[0])
        if zones[0] != zones[1] or ("date" in start) != ("date" in end):
            raise refuse(BAD_CALENDAR, "start_time and end_time must both be dates or both timestamps, with the same timezone, which is Asia/Shanghai when left out")
        if "date" in start:
            first, last = day(start["date"]), day(end["date"])
            if last < first:
                raise refuse(BAD_CALENDAR, "The event ends before it starts: end_time.date is its last day")
            return {"start": first.isoformat(), "end": last.isoformat()}
        first, last = seconds(start["timestamp"], "start_time.timestamp", BAD_CALENDAR), seconds(end["timestamp"], "end_time.timestamp", BAD_CALENDAR)
        if last <= first:
            raise refuse(BAD_CALENDAR, "end_time must be after start_time")
        return {"start": self.kept(first, zone), "end": self.kept(last, zone)} | ({"timezone": zones[0]} if zones[0] != self.state["timezone"] else {})

    # ------------------------------------------------------------------------------------------------
    # People.

    def person(self, value: str, kind: str, error: tuple[int, str]) -> int:
        if (kind, value) not in self.known:
            other = next((other for other in KINDS if (other, value) in self.known), None)
            raise refuse(error, f"{value!r:.80} is the {kind} of nobody here: " + (f"it is somebody's {other}, so say {other} as the type of id" if other else "find it by email or mobile with contact_v3_user_batchGetId, or in a group with im_v1_chatMembers_get"))
        return self.known[kind, value]

    def contact_v3_user_batchGetId(self, data: dict | None = None, params: dict | None = None) -> str:
        data, kind, found = data or {}, (params or {}).get("user_id_type", "open_id"), []
        if not data.get("emails") and not data.get("mobiles"):
            raise refuse(BAD_CONTACT, "Give emails or mobiles")
        for key, field in (("emails", "email"), ("mobiles", "mobile")):
            if len(data.get(key, [])) > 50:
                raise refuse(BAD_CONTACT, f"{key} holds at most 50")
            for value in data.get(key, []):
                # A number without a country code is of mainland China.
                asked = "+86" + value if key == "mobiles" and value[:1] != "+" else value.casefold()
                person = next((person["id"] for person in self.people.values() if person.get(field, "").casefold() == asked), None) if value else None
                found.append(({"user_id": person_id(person, kind)} if person else {}) | {field: value})
        return said({"user_list": found})

    def contact_v3_user_get(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        kind = (params or {}).get("user_id_type", "open_id")
        person = self.people[self.person(path["user_id"], kind, (41012, "user id invalid error"))]
        fields = ("name", "en_name", "email", "mobile", "job_title", "city", "country", "employee_no")
        leader = {"leader_user_id": person_id(person["manager"], kind)} if "manager" in person else {}
        return said({"user": {key: person_id(person["id"], key) for key in KINDS} | {key: person[key] for key in fields if key in person} | leader})

    # ------------------------------------------------------------------------------------------------
    # Groups.

    def members(self, chat: dict) -> list[int]:
        return chat["members"] if "members" in chat else [chat["person"]]

    def chat(self, identifier: str, error: tuple[int, str] = NO_CHAT) -> dict:
        if identifier not in self.chats:
            raise refuse(error, f"{identifier!r:.80} is no chat here: im_v1_chat_list gives the groups' chat_id")
        return self.chats[identifier]

    def inside(self, chat: dict, useUAT: bool) -> bool:
        return not useUAT or self.state["me"] in self.members(chat)

    def listed_chat(self, chat: dict, params: dict) -> dict:
        kind = params.get("user_id_type", "open_id")
        owner = {"owner_id": person_id(chat["owner"], kind), "owner_id_type": kind} if "owner" in chat else {}
        return {"chat_id": chat_id(chat), "name": chat["name"], "description": chat.get("description", "")} | owner | {"external": False, "chat_status": "normal"}

    def detailed_chat(self, chat: dict, params: dict) -> dict:
        if "person" in chat:
            return {"name": "", "description": "", "chat_mode": "p2p", "external": False, "user_count": "1", "bot_count": "1", "chat_status": "normal"}
        kind, listed = "public" if chat.get("public") else "private", self.listed_chat(chat, params)
        del listed["chat_id"]
        return listed | {"chat_mode": "group", "chat_type": kind, "user_count": str(len(chat["members"])), "bot_count": "1"}

    def im_v1_chat_list(self, params: dict | None = None, useUAT: bool = False) -> str:
        params = params or {}
        only(params, "params", BAD_CHAT, "user_id_type", "sort_type", "page_token", "page_size")
        chats = [chat for chat in self.state["chats"] if self.inside(chat, useUAT)]
        if (order := params.get("sort_type", "ByCreateTimeAsc")) == "ByActiveTimeDesc":
            # A group without messages comes last, unless it is new: it is as if its first were sent now.
            chats.sort(key=lambda chat: (chat["messages"][-1]["at"], chat["messages"][-1]["id"]) if chat["messages"] else (self.today.isoformat() + "T00:00:00", chat["id"]) if chat["id"] > self.base else ("", 0), reverse=True)
        page, more = paged(chats, chat_id, ["chats", order, useUAT], params, BAD_CHAT, 20, 100)
        return said({"items": [self.listed_chat(chat, params) for chat in page]} | more)

    def im_v1_chat_search(self, params: dict | None = None, useUAT: bool = False) -> str:
        params = params or {}
        query = params.get("query", "")
        seen = [chat for chat in self.state["chats"] if self.inside(chat, useUAT) or chat.get("public")] if len(query) <= 64 else []
        scores = [(hits(query, chat["name"], *(self.people[number][key] for number in chat["members"] for key in ("name", "en_name") if key in self.people[number]), start=True), chat) for chat in seen]
        found = [chat for score, chat in sorted(scores, key=lambda one: -one[0]) if score]
        page, more = paged(found, chat_id, ["search", query, useUAT], params, BAD_CHAT, 20, 100)
        return said({"items": [self.listed_chat(chat, params) for chat in page]} | more)

    def im_v1_chat_get(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        chat = self.chat(path["chat_id"])
        if self.inside(chat, useUAT):
            return said(self.detailed_chat(chat, params or {}))
        if "person" in chat:
            raise refuse(OUTSIDE, "This is a private chat of the bot with someone else")
        return said({"name": chat["name"]})

    def im_v1_chat_create(self, data: dict | None = None, params: dict | None = None) -> str:
        data, params = data or {}, params or {}
        only(data, "data", BAD_CHAT, "name", "description", "owner_id", "user_id_list", "chat_type", chat_mode="group", group_message_type="chat", membership_approval="no_approval_required", bot_id_list=[])
        only(params, "params", BAD_CHAT, "user_id_type", "uuid", set_bot_manager=False)
        kind, name, public = params.get("user_id_type", "open_id"), data.get("name", ""), data.get("chat_type", "private")
        if public not in ("private", "public"):
            raise refuse(BAD_CHAT, "chat_type must be private or public")
        if public == "public" and len(name.strip()) < 2:
            raise refuse((232042, "Public group chat's name should not be empty.") if not name.strip() else (232020, "Name can NOT be less than two characters for public chats."), "Give data.name")
        if len(data.get("user_id_list", [])) > 50:
            raise refuse(BAD_CHAT, "user_id_list holds at most 50: add the others with im_v1_chatMembers_create")
        invalid = (232043, "Your request contains unavailable ids.")
        owner = [self.person(data["owner_id"], kind, invalid)] if data.get("owner_id") else []
        members = list(dict.fromkeys(owner + [self.person(value, kind, invalid) for value in data.get("user_id_list", [])]))
        chat = {"id": self.base + self.new_number(), "name": name if name.strip() else "(no title)", "members": members, "messages": []}
        chat |= {"description": data["description"]} if data.get("description") else {}
        chat |= ({"owner": owner[0]} if owner else {}) | ({"public": True} if public == "public" else {}) | self.once(params, "uuid", self.state["chats"], BAD_CHAT, "a group was made")
        self.state["chats"].append(chat)
        return said({"chat_id": chat_id(chat)} | self.detailed_chat(chat, params))

    def once(self, params: dict, key: str, items: list[dict], error: tuple[int, str], done: str, least: int = 1, most: int = 50) -> dict:
        """The key under which a call wants to be done only once, unless it was."""
        if not (value := params.get(key)):
            return {}
        if not least <= len(value) <= most:
            raise refuse(error, f"{key} has {least} to {most} characters")
        if any(item.get(key) == value for item in items):
            raise refuse(error, f"With this {key} {done} already, and it is not done again: give a new one only if you want another")
        return {key: value}

    def im_v1_chatMembers_get(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, chat = params or {}, self.chat(path["chat_id"])
        if not self.inside(chat, useUAT):
            raise refuse(OUTSIDE, "The person signed in is not in this chat; the bot is: leave useUAT out")
        kind, members = params.get("member_id_type", "open_id"), self.members(chat)
        page, more = paged(members, int, ["members", chat["id"]], params, BAD_CHAT, 20, 100)
        return said({"items": [{"member_id_type": kind, "member_id": person_id(number, kind), "name": self.people[number]["name"]} for number in page]} | more | {"member_total": len(members)})

    def im_v1_chatMembers_create(self, path: dict, data: dict | None = None, params: dict | None = None, useUAT: bool = False) -> str:
        params, chat, wanted = params or {}, self.chat(path["chat_id"]), (data or {}).get("id_list", [])
        if params.get("succeed_type", 0) not in (0, 2):
            raise refuse(BAD_CHAT, "params.succeed_type 1 is not supported here: leave it out, and nobody is added unless everyone can be")
        if "person" in chat:
            raise refuse((232090, "Unsupported chat type."), "A private chat takes nobody else: make a group with im_v1_chat_create")
        if not self.inside(chat, useUAT):
            raise refuse(OUTSIDE, "The person signed in is not in this group; the bot is: leave useUAT out")
        if not wanted or (kind := params.get("member_id_type", "open_id")) not in KINDS:
            raise refuse((232027, "There are no valid members in the ID list specified in your request."), "Give the people in data.id_list; bots cannot be added here")
        numbers = [self.person(value, kind, (232043, "Your request contains unavailable ids.")) for value in dict.fromkeys(wanted)]
        if there := [self.people[number]["name"] for number in numbers if number in chat["members"]]:
            raise refuse(BAD_CHAT, f"In the group already: {', '.join(there)}. Leave them out")
        chat["members"].extend(numbers)
        return said({"invalid_id_list": [], "not_existed_id_list": [], "pending_approval_id_list": []})

    # ------------------------------------------------------------------------------------------------
    # Messages.

    def content(self, kind: str, content: str) -> dict:
        """What a message says, as the data has it, from what a call gives."""
        example = {"text": '{"text": "Hello"}', "post": '{"en_us": {"title": "News", "content": [[{"tag": "text", "text": "Hello"}]]}}'}
        if kind not in example:
            raise refuse(BAD_MESSAGE, "msg_type must be text or post: the others are not supported here")
        if len(content.encode("utf-8", "surrogatepass")) > (150 if kind == "text" else 30) * 1024:
            raise refuse((230025, "The length of the message content reaches its limit."), "A text has at most 150 KB, a post 30 KB")
        try:
            given = json.loads(content)
        except (ValueError, RecursionError):
            given = None
        wrong = refuse(BAD_MESSAGE, f"content of a {kind} must be a JSON text like {example[kind]}")
        if not isinstance(given, dict) or len(given) != 1:
            raise wrong
        [(key, value)] = given.items()
        if kind == "text":
            if key != "text" or not isinstance(value, str) or not value.strip():
                raise wrong
            if "<at " in AT.sub("", value):
                raise refuse(BAD_MESSAGE, 'A mention is written <at user_id="ou_...">Name</at>, or <at user_id="all"></at>')
            return {"text": AT.sub(lambda found: f'<at user_id="{self.mentioned(found[1])}"></at>', value)}
        if key not in LANGUAGES or problem(shape({"content": POST["properties"]["content"]}, title=TEXT), value, "post", {}):
            raise wrong
        paragraphs = []
        for paragraph in value["content"]:
            paragraphs.append([])
            for node in paragraph:
                if not isinstance(tag := node.get("tag"), str) or tag not in NODES:
                    raise refuse(BAD_MESSAGE, f"The tag of an element of a post must be one of {', '.join(NODES)}: others are not supported here")
                if tag == "at":
                    who = node.get("user_id")
                    node = {key: value for key, value in node.items() if key not in ("user_id", "user_name")} | ({"user": self.mentioned(who)} if isinstance(who, str) else {})
                if fault := problem(NODES[tag], node, tag, {}):
                    raise refuse(BAD_MESSAGE, f"In the post, {fault.replace("'user'", "'user_id'")}")
                paragraphs[-1].append(node)
        if not any(node["tag"] != "text" or node["text"].strip() for paragraph in paragraphs for node in paragraph):
            raise refuse(BAD_MESSAGE, "The post says nothing: give it text")
        return {"post": {"title": value.get("title", ""), "content": paragraphs}}

    def mentioned(self, value: str) -> int | str:
        return "all" if value == "all" else next((self.known[kind, value] for kind in KINDS if (kind, value) in self.known), None) or self.person(value, "open_id", BAD_MESSAGE)

    def shown_message(self, chat: dict, message: dict) -> dict:
        mentions: list[dict] = []

        def mark(who: str) -> str:
            if who == "all":
                return "@_all"
            mentions.append({"key": f"@_user_{len(mentions) + 1}", "id": person_id(int(who)), "id_type": "open_id", "name": self.people[int(who)]["name"]})
            return mentions[-1]["key"]

        def node(one: dict) -> dict:
            if one["tag"] != "at":
                return one
            return {"tag": "at", "user_id": mark(str(one["user"])), "user_name": self.people[one["user"]]["name"] if one["user"] != "all" else "", "style": one.get("style", [])}

        if "text" in message:
            content = {"text": AT.sub(lambda found: mark(found[1]), message["text"])}
        else:
            content = {"title": message["post"]["title"], "content": [[node(one) for one in paragraph] for paragraph in message["post"]["content"]]}
        shown = {"message_id": message_id(message["id"])}
        if parent := message.get("reply_to"):
            answers, root = {one["id"]: one.get("reply_to") for one in chat["messages"]}, parent
            while answers[root]:
                root = answers[root]
            shown |= {"root_id": message_id(root), "parent_id": message_id(parent)}
        at = str(int(datetime.fromisoformat(message["at"]).replace(tzinfo=self.zone).timestamp()) * 1000)
        bot = message["from"] == "app"
        sender = {"id": "cli_" + digest("app")[:16], "id_type": "app_id", "sender_type": "app"} if bot else {"id": person_id(message["from"]), "id_type": "open_id", "sender_type": "user"}
        shown |= {"msg_type": "text" if "text" in message else "post", "create_time": at, "update_time": at, "deleted": False, "updated": False, "chat_id": chat_id(chat), "sender": sender}
        return shown | {"body": {"content": said(content)}} | ({"mentions": mentions} if mentions else {})

    def send(self, chat: dict, data: dict, extra: dict) -> str:
        said_there = self.content(data["msg_type"], data["content"])
        key = self.once(data, "uuid", [message for other in self.chats.values() for message in other["messages"]], BAD_MESSAGE, "a message was sent")
        message = {"id": self.base + self.new_number(), "at": self.today.isoformat() + "T00:00:00", "from": "app"} | said_there | extra | key
        chat["messages"].append(message)
        return said(self.shown_message(chat, message))

    def im_v1_message_create(self, data: dict, params: dict) -> str:
        kind, receiver = params["receive_id_type"], data["receive_id"]
        if kind == "chat_id":
            return self.send(self.chat(receiver, (230034, "The receive_id is invalid")), data, {})
        if kind == "email":
            person = next((person["id"] for person in self.people.values() if person.get("email", "").casefold() == receiver.casefold() != ""), None)
            if not person:
                raise refuse((230034, "The receive_id is invalid"), f"{receiver!r:.80} is the email of nobody here")
        else:
            person = self.person(receiver, kind, (230034, "The receive_id is invalid"))
        chat = next((chat for chat in self.state["direct"] if chat["person"] == person), None)
        if chat is None:
            self.state["direct"].append(chat := {"id": self.base + self.new_number(), "person": person, "messages": []})
        return self.send(chat, data, {})

    def im_v1_message_reply(self, data: dict, path: dict) -> str:
        only(data, "data", BAD_MESSAGE, "content", "msg_type", "uuid", reply_in_thread=False)
        for chat in self.chats.values():
            for message in chat["messages"]:
                if message_id(message["id"]) == path["message_id"]:
                    return self.send(chat, data, {"reply_to": message["id"]})
        raise refuse(BAD_MESSAGE, f"{path['message_id']!r:.80} is no message here: im_v1_message_list gives their message_id")

    def im_v1_message_list(self, params: dict) -> str:
        if params["container_id_type"] != "chat":
            raise refuse(BAD_MESSAGE, "container_id_type must be chat: threads are not supported here")
        chat, order = self.chat(params["container_id"], BAD_MESSAGE), params.get("sort_type", "ByCreateTimeAsc")
        first, last = (seconds(params[key], key, BAD_MESSAGE) if params.get(key) else otherwise for key, otherwise in (("start_time", 0), ("end_time", LATEST)))
        if last < first:
            raise refuse(BAD_MESSAGE, "end_time is before start_time")
        found = [shown for shown in (self.shown_message(chat, message) for message in chat["messages"]) if first <= int(shown["create_time"]) // 1000 <= last]
        page, more = paged(found[::-1] if order == "ByCreateTimeDesc" else found, lambda shown: shown["message_id"], ["messages", chat["id"], order, first, last], params, BAD_MESSAGE, 20, 50)
        return said(more | {"items": page})

    # ------------------------------------------------------------------------------------------------
    # Calendars.

    def signed_in(self, useUAT: bool) -> None:
        if not useUAT:
            raise refuse(NO_ACCESS, "The app itself has no calendar here: set useUAT to true to use the calendars of the person signed in")

    def calendar(self, path: dict, useUAT: bool, write: bool = False) -> int | None:
        """The shared calendar a call names, or None for the person's own."""
        self.signed_in(useUAT)
        identifier = path["calendar_id"]
        if identifier == calendar_id("person", self.state["me"]):
            return None
        for number, calendar in self.calendars.items():
            if calendar_id("shared", number) == identifier:
                if write and calendar["role"] == "reader":
                    raise refuse(NO_ACCESS, f"The person signed in may only read the calendar {calendar['name']}")
                return number
        if any(calendar_id("person", number) == identifier for number in self.people):
            raise refuse(NO_ACCESS, "This is someone else's calendar: calendar_v4_freebusy_list tells when they are busy")
        raise refuse((191000, "calendar not found"), f"{identifier!r:.80} is no calendar_id here: calendar_v4_calendar_list gives them")

    def shown_calendar(self, number: int | None) -> dict:
        me = self.state["me"]
        calendar = {"name": self.people[me]["name"], "role": "owner"} if number is None else self.calendars[number]
        identifier, kind = (calendar_id("person", me), "primary") if number is None else (calendar_id("shared", number), "shared")
        return {"calendar_id": identifier, "summary": calendar["name"], "description": calendar.get("description", ""), "type": kind, "is_deleted": False, "is_third_party": False, "role": calendar["role"]}

    def calendar_v4_calendar_primary(self, params: dict | None = None, useUAT: bool = False) -> str:
        self.signed_in(useUAT)
        return said({"calendars": [{"calendar": self.shown_calendar(None), "user_id": person_id(self.state["me"], (params or {}).get("user_id_type", "open_id"))}]})

    def calendar_v4_calendar_list(self, params: dict | None = None, useUAT: bool = False) -> str:
        params = params or {}
        self.signed_in(useUAT)
        only(params, "params", BAD_CALENDAR, "page_size", "page_token", sync_token="")
        page, more = paged([None, *self.calendars], lambda number: number, ["calendars"], params, BAD_CALENDAR, 500, 1000, 50)
        return said(more | {"calendar_list": [self.shown_calendar(number) for number in page]})

    def calendar_v4_freebusy_list(self, data: dict, params: dict | None = None, useUAT: bool = False) -> str:
        only(data, "data", BAD_CALENDAR, "time_min", "time_max", "user_id", "include_external_calendar", "only_busy", room_id="")
        if not data.get("user_id"):
            raise refuse(BAD_CALENDAR, "Give data.user_id, one person's")
        person, bounds = self.person(data["user_id"], (params or {}).get("user_id_type", "open_id"), (195100, "user is dismiss or not exist in the tenant")), []
        for key in ("time_min", "time_max"):
            try:
                at = datetime.fromisoformat(data[key]) if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?([Zz]|[+-][0-9]{2}:[0-9]{2})", data[key]) else None
            except ValueError:
                at = None
            if at is None or not 1970 < at.year < 2499:
                raise refuse(BAD_CALENDAR, f"{key} must be a time with its offset, such as 2026-12-28T09:00:00+08:00")
            bounds.append(at)
        if not timedelta() < bounds[1] - bounds[0] <= 90 * DAY:
            raise refuse(BAD_CALENDAR, "time_max must be after time_min, by at most 90 days")
        first, last = (at.timestamp() for at in bounds)
        spans = sorted(
            self.span(event) for event in self.state["events"]
            if self.attends(event, person) and (data.get("only_busy", True) is False or event.get("free_busy_status", "busy") == "busy")
        )
        return said({"freebusy_list": [{key: datetime.fromtimestamp(at, bounds[0].tzinfo).isoformat() for key, at in zip(("start_time", "end_time"), span)} for span in spans if span[0] < last and span[1] > first]})

    # ------------------------------------------------------------------------------------------------
    # Events.

    def attends(self, event: dict, person: int) -> bool:
        return event.get("organizer") == person or any(invitee.get("person") == person and invitee["reply"] != "decline" for invitee in event["invitees"])

    def invitation(self, event: dict) -> dict | None:
        """The person signed in as an invitee of the event."""
        return next((invitee for invitee in event["invitees"] if invitee.get("person") == self.state["me"]), None)

    def event(self, path: dict, useUAT: bool, write: bool = False) -> tuple[dict, bool]:
        """The event a call names, and whether the calendar it names organizes it."""
        number, event = self.calendar(path, useUAT, write), self.events.get(path["event_id"])
        if event:
            if event.get("calendar") == number if number else event.get("organizer") == self.state["me"]:
                return event, True
            if number is None and self.invitation(event):
                return event, False
        raise refuse(NO_EVENT, f"{path['event_id']!r:.80} is no event of this calendar: calendar_v4_calendarEvent_list gives their event_id")

    def on(self, number: int | None) -> list[dict]:
        """The events of a calendar in order of start."""
        events = [event for event in self.state["events"] if (self.attends(event, self.state["me"]) if number is None else event.get("calendar") == number)]
        return sorted(events, key=self.span)

    def shown_event(self, event: dict, params: dict) -> dict:
        kind, invited = params.get("user_id_type", "open_id"), self.invitation(event)
        if "organizer" in event:
            organizer, calendar = {"user_id": person_id(event["organizer"], kind), "display_name": self.people[event["organizer"]]["name"]}, calendar_id("person", event["organizer"])
        else:
            organizer, calendar = {"display_name": self.calendars[event["calendar"]]["name"]}, calendar_id("shared", event["calendar"])
        shown = {"event_id": event_id(event), "organizer_calendar_id": calendar, "summary": event["summary"], "description": event.get("description", "")}
        for key, at in zip(("start", "end"), self.span(event)):
            shown[key + "_time"] = {"date": event[key], "timezone": "UTC"} if len(event[key]) == 10 else {"timestamp": str(at), "timezone": self.zone_in(event).key}
        meeting = event.get("meeting", "vc" if event["invitees"] else None)
        if meeting == "vc":
            shown["vchat"] = {"vc_type": "vc", "meeting_url": f"https://vc.feishu.cn/j/{10**8 + int(digest('meeting', event['id'])[:12], 16) % (9 * 10**8)}"}
        elif meeting:
            shown["vchat"] = {"vc_type": "no_meeting"} if meeting == "no_meeting" else {"vc_type": "third_party", "meeting_url": meeting}
        shown |= {key: event.get(key, values[0]) for key, values in CHOICES.items()}
        shown |= {"location": event["location"]} if "location" in event else {}
        status = "tentative" if invited and invited["reply"] in ("needs_action", "tentative") else "confirmed"
        return shown | {"reminders": [{"minutes": minutes} for minutes in event.get("reminders", [])], "recurrence": "", "status": status, "is_exception": False, "event_organizer": organizer}

    def fields(self, data: dict) -> dict:
        """What a call says of an event, as the data has it."""
        only(data, "data", BAD_CALENDAR, "summary", "description", "need_notification", "start_time", "end_time", "vchat", *CHOICES, "location", "reminders", color=-1, recurrence="", schemas=[], attachments=[])
        found = {key: data[key] for key in ("summary", "description", *CHOICES) if key in data}
        for key, most in (("summary", 1000), ("description", 40960)):
            if len(data.get(key, "")) > most:
                raise refuse(BAD_CALENDAR, f"{key} has at most {most} characters")
        if "start_time" in data or "end_time" in data:
            if not {"start_time", "end_time"} <= set(data):
                raise refuse(BAD_CALENDAR, "Give start_time and end_time together: one alone changes nothing")
            found |= self.times(data["start_time"], data["end_time"])
        if vchat := data.get("vchat"):
            only(vchat, "data.vchat", BAD_CALENDAR, "vc_type", "meeting_url")
            kind, link = vchat.get("vc_type"), vchat.get("meeting_url")
            if kind not in ("vc", "no_meeting", "third_party") or (kind == "third_party") != bool(link) or link and not re.fullmatch(r"https?://\S{1,1990}", link):
                raise refuse(BAD_CALENDAR, "vchat.vc_type must be vc, no_meeting, or third_party with a meeting_url, a link that begins with https://")
            found["meeting"] = link or kind
        if location := data.get("location"):
            only(location, "data.location", BAD_CALENDAR, "name", "address")
            if any(not value.strip() or len(value) > (512 if key == "name" else 255) for key, value in location.items()):
                raise refuse(BAD_CALENDAR, "location.name has 1 to 512 characters, location.address 1 to 255")
            found["location"] = location
        if "reminders" in data:
            found["reminders"] = [reminder.get("minutes") for reminder in data["reminders"]]
            if any(minutes is None or isinstance(minutes, float) and not minutes.is_integer() or abs(minutes) > 20160 for minutes in found["reminders"]):
                raise refuse(BAD_CALENDAR, "Each reminder needs minutes, a whole number from -20160 to 20160")
            found["reminders"] = [int(minutes) for minutes in found["reminders"]]
        return found

    def calendar_v4_calendarEvent_list(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, number = params or {}, self.calendar(path, useUAT)
        only(params, "params", BAD_CALENDAR, "page_size", "anchor_time", "page_token", "start_time", "end_time", "user_id_type", sync_token="")
        first, last, anchor = (seconds(params[key], key, BAD_CALENDAR) if params.get(key) else None for key in ("start_time", "end_time", "anchor_time"))
        ranged = first is not None or last is not None
        if ranged and (first is None or last is None or last <= first):
            raise refuse(BAD_CALENDAR, "Give start_time and end_time together, the end after the start")
        if ranged and (anchor or params.get("page_token")):
            raise refuse(BAD_CALENDAR, "start_time and end_time cannot be used with anchor_time or page_token")
        found = [event for event in self.on(number) if (self.span(event)[0] < last and self.span(event)[1] > first if ranged else self.span(event)[1] > (anchor or 0))]
        page, more = paged(found, event_id, ["events", number, anchor], params, BAD_CALENDAR, 500, 1000, 50)
        return said((more | {"page_token": ""} if ranged else more) | {"items": [self.shown_event(event, params) for event in page]})

    def calendar_v4_calendarEvent_search(self, data: dict, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, number, query, wanted = params or {}, self.calendar(path, useUAT), data["query"], data.get("filter", {})
        only(wanted, "data.filter", BAD_CALENDAR, "start_time", "end_time", "user_ids", room_ids=[], chat_ids=[])
        if len(query) > 200:
            raise refuse(BAD_CALENDAR, "query has at most 200 characters")
        first, last, days = 0, LATEST, None
        if "start_time" not in wanted and "end_time" not in wanted:
            first, last = self.now - 30 * DAY.total_seconds(), self.now
        for key in ("start_time", "end_time"):
            if key not in wanted:
                continue
            given = wanted[key]
            zone_of(given.get("timezone", "UTC"))
            if ("date" in given) == ("timestamp" in given):
                raise refuse(BAD_CALENDAR, f"filter.{key} needs a date or a timestamp, not both")
            if "date" in given:
                # Lark takes days as they are in UTC.
                days = ZoneInfo("UTC")
                at = datetime.combine(day(given["date"]), time(), UTC).timestamp() + (DAY.total_seconds() if key == "end_time" else 0)
            else:
                at = seconds(given["timestamp"], f"filter.{key}.timestamp", BAD_CALENDAR)
            first, last = (at, last) if key == "start_time" else (first, at)
        if last <= first:
            raise refuse(BAD_CALENDAR, "filter.end_time must be after filter.start_time")
        people = [self.person(value, params.get("user_id_type", "open_id"), BAD_CALENDAR) for value in wanted.get("user_ids", [])]
        found = [event for event in self.on(number) if self.span(event, days)[0] < last and self.span(event, days)[1] > first and (not people or any(self.attends(event, person) for person in people))]
        if query.strip():
            scores = {event["id"]: hits(query, event["summary"], start=True) for event in found}
            found = sorted((event for event in found if scores[event["id"]]), key=lambda event: -scores[event["id"]])
        size = max(10, params.get("page_size", 20))
        page, more = paged(found, event_id, ["found", number, query, wanted], params | {"page_size": size}, BAD_CALENDAR, 20, 100)
        return said({"items": [self.shown_event(event, params) for event in page], "page_token": more["page_token"]})

    def calendar_v4_calendarEvent_get(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, (event, organizes) = params or {}, self.event(path, useUAT)
        only(params, "params", BAD_CALENDAR, "need_attendee", "max_attendee_num", "user_id_type", need_meeting_settings=False)
        shown = self.shown_event(event, params)
        if params.get("need_attendee"):
            page, more = paged(self.attendees(event, organizes, params), lambda attendee: attendee["attendee_id"], [], {"page_size": params.get("max_attendee_num", 10)}, BAD_CALENDAR, 10, 100)
            shown |= {"attendees": page, "has_more_attendee": more["has_more"]}
        return said({"event": shown})

    def calendar_v4_calendarEvent_create(self, data: dict, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, number = params or {}, self.calendar(path, useUAT, write=True)
        event = {"id": self.base + self.new_number(), "summary": ""} | self.fields(data) | {"invitees": []} | ({"organizer": self.state["me"]} if number is None else {"calendar": number})
        event |= self.once(params, "idempotency_key", self.state["events"], BAD_CALENDAR, "an event was made", 32, 128)
        self.state["events"].append(event)
        return said({"event": self.shown_event(event, params)})

    def calendar_v4_calendarEvent_patch(self, path: dict, data: dict | None = None, params: dict | None = None, useUAT: bool = False) -> str:
        (event, organizes), found = self.event(path, useUAT, write=True), self.fields(data or {})
        if not organizes and event.get("attendee_ability") != "can_modify_event":
            raise refuse(NO_RIGHT, "Only its organizer can change this event")
        if not all(found.get(key, "-").strip() for key in ("summary", "description")):
            raise refuse(BAD_CALENDAR, "An empty summary or description changes nothing: leave it out")
        if not found or all(event.get(key, CHOICES.get(key, [None])[0]) == value for key, value in found.items()):
            raise refuse(BAD_CALENDAR, "Nothing would change: give in data what is to be another value")
        if "start" in found:
            event.pop("timezone", None)
        event.update(found)
        return said({"event": self.shown_event(event, params or {})})

    def calendar_v4_calendarEvent_delete(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        event, organizes = self.event(path, useUAT, write=True)
        if (params or {}).get("need_notification", "true") not in ("true", "false"):
            raise refuse(BAD_CALENDAR, "need_notification must be true or false")
        if not organizes:
            raise refuse(NO_RIGHT, "Only its organizer can delete this event: decline it with calendar_v4_calendarEvent_reply")
        self.state["events"].remove(event)
        return said({})

    def calendar_v4_calendarEvent_reply(self, data: dict, path: dict, useUAT: bool = False) -> str:
        event, organizes = self.event(path, useUAT)
        invited = None if organizes else self.invitation(event)
        if not invited:
            raise refuse(NO_RIGHT, "The person signed in is not invited through this calendar, so there is nothing to reply to")
        if invited["reply"] == data["rsvp_status"]:
            raise refuse(BAD_CALENDAR, f"The reply is {data['rsvp_status']} already")
        invited["reply"] = data["rsvp_status"]
        return said({})

    # ------------------------------------------------------------------------------------------------
    # Invitees.

    def attendees(self, event: dict, organizes: bool, params: dict) -> list[dict]:
        if not organizes and event.get("attendee_ability", "none") == "none":
            raise refuse((194001, "no permission to list event attendees"), "The organizer does not show who is invited")
        kind = params.get("user_id_type", "open_id")
        organizer = [{"person": event["organizer"], "reply": "accept"}] if "organizer" in event else []
        shown = []
        for invitee in organizer + event["invitees"]:
            who = {"display_name": self.people[invitee["person"]]["name"], "user_id": person_id(invitee["person"], kind)} if "person" in invitee else {"display_name": invitee["email"], "third_party_email": invitee["email"]}
            shown.append({
                "type": "user" if "person" in invitee else "third_party", "attendee_id": attendee_id(event, invitee), "rsvp_status": invitee["reply"], "is_optional": invitee.get("optional", False),
                "is_organizer": "person" in invitee and invitee["person"] == event.get("organizer"), "is_external": "email" in invitee, **who,
            })
        return shown

    def calendar_v4_calendarEventAttendee_list(self, path: dict, params: dict | None = None, useUAT: bool = False) -> str:
        params, (event, organizes) = params or {}, self.event(path, useUAT)
        only(params, "params", BAD_CALENDAR, "user_id_type", "page_token", "page_size", need_resource_customization=False)
        page, more = paged(self.attendees(event, organizes, params), lambda attendee: attendee["attendee_id"], ["attendees", event["id"]], params, BAD_CALENDAR, 20, 100)
        return said({"items": page} | more)

    def named(self, given: dict, kind: str) -> dict:
        """Whom an element of ``attendees`` or ``delete_ids`` means."""
        kinds = {"user": "user_id", "third_party": "third_party_email"}
        if given.get("type") not in kinds:
            raise refuse(BAD_CALENDAR, "The type of an invitee must be user, with a user_id, or third_party, with a third_party_email: groups and rooms are not supported here, so give people one by one and write the room in location")
        only(given, "invitee", BAD_CALENDAR, "type", "is_optional", kinds[given["type"]])
        value = given.get(kinds[given["type"]], "")
        if given["type"] == "user":
            return {"person": self.person(value, kind, NO_ATTENDEE)}
        if not re.fullmatch(EMAIL, value):
            raise refuse(BAD_CALENDAR, f"{value!r:.80} is no email address")
        if any(person.get("email", "").casefold() == value.casefold() for person in self.people.values()):
            raise refuse(BAD_CALENDAR, f"{value} is a colleague's: give type user and the user_id contact_v3_user_batchGetId finds")
        return {"email": value}

    def calendar_v4_calendarEventAttendee_create(self, path: dict, data: dict | None = None, params: dict | None = None, useUAT: bool = False) -> str:
        (event, organizes), data, params = self.event(path, useUAT, write=True), data or {}, params or {}
        only(data, "data", BAD_CALENDAR, "attendees", "need_notification", instance_start_time_admin="", is_enable_admin=False, add_operator_to_attendee=True)
        if not organizes and event.get("attendee_ability") not in ("can_invite_others", "can_modify_event"):
            raise refuse(NO_RIGHT, "Only its organizer can invite to this event")
        if not data.get("attendees"):
            raise refuse(BAD_CALENDAR, "Give the invitees in data.attendees")
        for given in data["attendees"]:
            who = self.named(given, params.get("user_id_type", "open_id"))
            if who.get("person", 0) == event.get("organizer") or any(who.get("person", 0) == invitee.get("person") or who.get("email", "").casefold() == invitee.get("email", "-").casefold() for invitee in event["invitees"]):
                raise refuse(BAD_CALENDAR, f"{self.people[who['person']]['name'] if 'person' in who else who['email']} organizes this event or is invited already. Nobody was added: leave them out")
            event["invitees"].append(who | {"reply": "needs_action"} | ({"optional": True} if given.get("is_optional") else {}))
        return said({"attendees": self.attendees(event, True, params)})

    def calendar_v4_calendarEventAttendee_batchDelete(self, path: dict, data: dict | None = None, params: dict | None = None, useUAT: bool = False) -> str:
        (event, organizes), data, params = self.event(path, useUAT, write=True), data or {}, params or {}
        only(data, "data", BAD_CALENDAR, "attendee_ids", "delete_ids", "need_notification", instance_start_time_admin="", is_enable_admin=False)
        if not organizes:
            raise refuse(NO_RIGHT, "Only its organizer can take invitees off this event")
        named = [self.named(given, params.get("user_id_type", "open_id")) for given in data.get("delete_ids", [])]
        wanted = {attendee_id(event, who if "person" in who else {"email": next((one["email"] for one in event["invitees"] if one.get("email", "").casefold() == who["email"].casefold()), who["email"])}) for who in named} | set(data.get("attendee_ids", []))
        if not wanted:
            raise refuse(BAD_CALENDAR, "Give attendee_ids or delete_ids")
        if not wanted <= {attendee_id(event, invitee) for invitee in event["invitees"]}:
            raise refuse(NO_ATTENDEE, "Someone given is not an invitee of this event, or organizes it. Nobody was taken off: calendar_v4_calendarEventAttendee_list gives each attendee_id")
        event["invitees"][:] = [invitee for invitee in event["invitees"] if attendee_id(event, invitee) not in wanted]
        return said({})
