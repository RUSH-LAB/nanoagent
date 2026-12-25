"""Gmail, through Google's own connector.

The tools, their schemas (connector.json, its tools/list) and what they return are those of Google's Gmail MCP server at
its address for agents that cannot ask a person for approval, https://gmailmcp.googleapis.com/mcp/v1self, as it answered on
2026-12-24 (https://developers.google.com/workspace/gmail/api/reference/mcp). It drafts and labels; it cannot send. The
server's code is not public: none of it is here. Its answer to initialize also says "provided by Keep API", an evident
mistake left out.

What Gmail does follows Google's documentation: the tools' own descriptions, and

  * developers.google.com/workspace/guides/mcp-elicitation: what needs a person's approval: trashing, leaving spam, and a
    filter that trashes, archives or keeps out of spam. A client that cannot ask gets the error UNAPPROVED;
  * developers.google.com/workspace/gmail/api/guides/filtering: a search looks at messages, not whole threads; a date is
    midnight PST, here always UTC-8;
  * .../guides/labels: labels are on messages; .../guides/drafts: a changed draft gets a new message id;
  * .../guides/threads: a draft is in a thread only when its subject matches, and a reply has In-Reply-To and References;
  * update_draft's description: what is given overwrites the draft's, so a new body replaces the original quoted in the old;
  * .../guides/filter_settings: a size's MB is 2**20 bytes; .../reference/rest/v1/users.settings.filters: a size is the
    whole email's, and ``to`` is anyone in to, cc or bcc, whom ``example@`` names too. A search's ``to:`` and sizes are
    taken to be the same;
  * support.google.com/mail/answer/7190: the search operators.

Where Google documents nothing, the choice made here is this:

  * threads come newest first, by their newest message that matches; a search shows a thread's newest 5 messages;
  * a word finds the whole word, whatever its case, accents or plural s, in the subject, the text, the names, the addresses
    and the attachments' names. ``a b OR c`` is a and (b or c). ``subject:team dinner`` ties only team to the subject. An
    unknown operator is an error;
  * a snippet is the text's first 200 characters; empty fields are left out; a pageSize above 50 is 50;
  * the errors' words, but for UNAPPROVED; a thread keeps its trashed messages, labelled TRASH, and hides its spam;
  * a field the schemas do not name is an error, and so is an unknown label or putting a message in spam in the inbox;
  * a reply's draft holds its body, then the original's, quoted; without a subject it gets Re: and the original's, and
    without a recipient it has none. A draft whose subject does not match its thread's gets a thread of its own;
  * a filter that exists already is not made again: create_filter returns it;
  * a new message in a thread does not get the thread's labels; the account has no signature.

The data file: ``account`` {name, email}; ``labels``, the person's own [{id, name}], maybe with the colorPreset, color,
labelListVisibility and messageListVisibility of the connector's Label; ``messages``; maybe ``drafts`` and ``filters``. A
message has ``id``; ``thread``, the id its conversation shares; ``at``, its local date and time, and ``zone``, that time's
IANA zone; ``from``, an address, maybe as ``Name <address>``; ``to``, a list of them, maybe ``cc`` and ``bcc``; ``subject``;
``text``, the plain body, and maybe ``html``; ``labels``, label ids; and maybe ``attachments`` [{filename, mimeType, size}],
whose contents no tool returns. Besides Gmail's label ids, CATEGORY_PURCHASES and CATEGORY_RESERVATIONS are what
``category:purchases`` and ``category:reservations`` find; the connector shows neither. A draft is a message with ``draft``,
its own id, whose one label is DRAFT, whose ``text`` may be missing beside ``html``, and maybe with ``replyTo``, the id of
the message it answers. A filter is as the connector returns it: {id, criteria, action}. No message is from a mailing list,
snoozed or muted.
"""

import base64
import calendar
import functools
import hashlib
import html
import json
import re
import unicodedata
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta, timezone
from email import policy
from email.message import EmailMessage
from email.utils import format_datetime, parseaddr
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo

from apps import App, ToolError, problem

TABS = ["CATEGORY_PERSONAL", "CATEGORY_SOCIAL", "CATEGORY_PROMOTIONS", "CATEGORY_UPDATES", "CATEGORY_FORUMS"]
SYSTEM = ["INBOX", "TRASH", "UNREAD", "STARRED", "IMPORTANT", "SENT", "DRAFT", "SPAM", "CHAT", *TABS]
# What category: finds beside a tab, and no tool shows.
UNSHOWN = ["CATEGORY_PURCHASES", "CATEGORY_RESERVATIONS"]
PST = timezone(timedelta(hours=-8))
ADDRESS = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+", re.ASCII)
MOST_ATTACHED = 25 * 2**20
# mcp-elicitation, "Error handling and parameter binding".
UNAPPROVED = "Action could not be completed. This action requires user confirmation, which this client does not support. Use a client that supports form elicitation to perform this action."
# The links that make a message have what has: names.
LINKS = {
    "drive": r"(?:drive|docs)\.google\.com/", "document": r"docs\.google\.com/document/", "spreadsheet": r"docs\.google\.com/spreadsheets/",
    "presentation": r"docs\.google\.com/presentation/", "youtube": r"(?:youtube\.com|youtu\.be)/",
}
STARS = {
    "yellow-star", "orange-star", "red-star", "purple-star", "blue-star", "green-star", "red-bang", "orange-guillemet", "yellow-bang", "green-check",
    "blue-info", "purple-question",
}
TOKEN = re.compile(r'\s*(?:(?P<mark>[(){}]|-(?=\S))|(?P<exact>\+(?=[\w"])(?:"[^"]*"|[^\s(){}"]+)|"[^"]*")|(?P<operator>[A-Za-z]\w*:)|(?P<word>[^\s(){}"]+))')

Matches = Callable[[dict], bool]


def closed(schema):
    """The schema, its objects taking only the properties they name."""
    if isinstance(schema, list):
        return [closed(item) for item in schema]
    if not isinstance(schema, dict):
        return schema
    return {key: closed(value) for key, value in schema.items()} | ({"additionalProperties": False} if isinstance(schema.get("properties"), dict) and schema.get("type") == "object" else {})


TOOLS = {known["name"]: closed(known["inputSchema"]) for known in json.loads(Path(__file__).with_name("connector.json").read_text(encoding="utf-8"))["tools"]}
# The data file's form: a label's look and a filter are the connector's own.
TEXT, TEXTS = {"type": "string"}, {"type": "array", "items": {"type": "string"}}
LOOK = {field: TOOLS["create_label"]["properties"][field] for field in ("colorPreset", "color", "labelListVisibility", "messageListVisibility")}
MESSAGE = {
    **dict.fromkeys(("id", "thread", "at", "zone", "from", "subject"), TEXT), "to": TEXTS, "labels": TEXTS, "cc": TEXTS, "bcc": TEXTS, "text": TEXT, "html": TEXT,
    "attachments": {"type": "array", "items": {"type": "object", "properties": {"filename": TEXT, "mimeType": TEXT, "size": {"type": "integer"}}, "required": ["filename", "mimeType"]}},
}
NEEDED = ["id", "thread", "at", "zone", "from", "to", "subject", "labels"]
DATA = closed({
    "type": "object", "required": ["account", "labels", "messages"],
    "properties": {
        "account": {"type": "object", "properties": {"name": TEXT, "email": TEXT}, "required": ["name", "email"]},
        "labels": {"type": "array", "items": {"type": "object", "properties": {"id": TEXT, "name": TEXT, **LOOK}, "required": ["id", "name"]}},
        "messages": {"type": "array", "items": {"type": "object", "properties": MESSAGE, "required": [*NEEDED, "text"]}},
        "drafts": {"type": "array", "items": {"type": "object", "properties": {"draft": TEXT, "replyTo": TEXT, **MESSAGE}, "required": ["draft", *NEEDED]}},
        "filters": {"type": "array", "items": {"type": "object", "properties": {"id": TEXT, **TOOLS["create_filter"]["properties"]}, "required": ["id", "criteria", "action"]}},
    },
})
DEFS = TOOLS["create_label"]["$defs"] | TOOLS["create_filter"]["$defs"]


def invalid(message: str) -> ToolError:
    return ToolError(f"INVALID_ARGUMENT: {message}")


def full(fields: dict) -> dict:
    """The fields that are not empty."""
    return {key: value for key, value in fields.items() if value}


def instant(message: dict) -> datetime:
    return datetime.fromisoformat(message["at"]).replace(tzinfo=ZoneInfo(message["zone"])).astimezone(UTC)


def address(who: str) -> str:
    return parseaddr(who)[1]


def view_url(place: str, item: str) -> str:
    return f"https://mail.google.com/mail/#{place}/{item}"


def one_line(text: str) -> bool:
    """Whether no character in it ends a line: an email's headers take none."""
    return text.splitlines() in ([], [text])


def topic(subject: str) -> str:
    """A subject without its Re: and Fwd:."""
    return re.sub(r"^(?:(?:re|fwd?):\s*)+", "", subject.strip(), flags=re.I)


@functools.lru_cache(maxsize=None)
def words(text: str) -> tuple[str, ...]:
    """The text's words, in order: a number keeps its decimals, and the commas between its thousands go."""
    plain = "".join(letter for letter in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(letter))
    return tuple(word.replace(",", "") for word in re.findall(r"(?:\d{1,3}(?:,\d{3})+(?!,?\d)|\d+)(?:\.\d+)*(?![^\W_])|[^\W_]+", plain))


def places(wanted: tuple[str, ...], text: tuple[str, ...], exact: bool) -> list[int]:
    """Where in ``text`` the words ``wanted`` stand one after another."""

    def same(one: str, other: str) -> bool:
        return one == other or not exact and any(short + end == long for end in ("s", "es") for short, long in ((one, other), (other, one)))

    return [at for at in range(len(text) - len(wanted) + 1) if all(map(same, wanted, text[at:at + len(wanted)]))]


class Text(HTMLParser):
    """The text of an HTML body, a line for each block."""

    def __init__(self, source: str) -> None:
        super().__init__()
        self.parts, self.hidden = [], 0
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attributes):
        self.hidden += tag in ("head", "style", "script")
        if re.fullmatch(r"p|div|br|li|tr|table|ul|ol|blockquote|h\d", tag):
            self.parts.append("\n- " if tag == "li" else "\n")

    def handle_endtag(self, tag):
        self.hidden = max(0, self.hidden - (tag in ("head", "style", "script")))
        if re.fullmatch(r"p|h\d", tag):
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(re.sub(r"\s+", " ", data))

    def __str__(self):
        return re.sub(r"\n{3,}", "\n\n", re.sub(r" *\n *", "\n", "".join(self.parts))).strip()


def body(message: dict) -> str:
    """The plain text, made from the HTML when there is no other."""
    return message["text"] if "text" in message else str(Text(message.get("html", "")))


def mime(message: dict) -> EmailMessage:
    """The message as an email, without its attachments."""
    made = EmailMessage(policy=policy.SMTP)
    for header in ("from", "to", "cc", "bcc", "subject"):
        if value := message.get(header):
            made[header.capitalize()] = value if isinstance(value, str) else ", ".join(value)
    made["Date"] = format_datetime(instant(message).astimezone(ZoneInfo(message["zone"])))
    made["Message-ID"] = message_id(message["id"])
    if "replyTo" in message:
        made["In-Reply-To"] = made["References"] = message_id(message["replyTo"])
    made.set_content(body(message))
    if "html" in message:
        made.add_alternative(message["html"], subtype="html")
        made.set_boundary(f"=={message['id']}==")
    return made


def message_id(message: str) -> str:
    """The Message-ID header of the message with this id."""
    return f"<{message}@mail.gmail.com>"


def size(message: dict) -> int:
    """The whole email's bytes, each attachment's in base64, in lines of 76 characters, but not its few headers."""
    encoded = [(item.get("size", 0) + 2) // 3 * 4 for item in message.get("attachments", [])]
    return len(mime(message).as_bytes()) + sum(count + (count + 75) // 76 * 2 for count in encoded)


class Query:
    """A search in Gmail's syntax. ``matches`` says whether a message fits it, and ``trash`` whether it asks for the trash."""

    def __init__(self, text: str, app: "Gmail") -> None:
        self.app, self.trash = app, False
        self.tokens: list[tuple[str, str]] = []
        at = 0
        while at < len(text.rstrip()):
            if (found := TOKEN.match(text, at)) is None:
                raise invalid(f"query: a quotation mark is not closed: {text[at:].strip()}")
            self.tokens.append((found.lastgroup, found[found.lastgroup]))
            at = found.end()
        # Each may stand inside the one before it.
        if sum(kind == "mark" and value in "({-" for kind, value in self.tokens) > 100:
            raise invalid("query: it has more than 100 brackets and exclusions")
        self.matches = self.all(None, None)

    def peek(self) -> tuple[str, str] | None:
        return self.tokens[0] if self.tokens else None

    def all(self, field: str | None, closing: str | None) -> Matches:
        """What follows, up to ``closing``: every part must fit. ``field`` is the operator whose value this is."""
        parts = []
        while self.peek() != (closing and ("mark", closing)):
            if parts and self.peek() == ("word", "AND"):
                self.tokens.pop(0)
            parts.append(self.any(field))
        if closing:
            self.tokens.pop(0)
        return lambda message: all(part(message) for part in parts)

    def any(self, field: str | None) -> Matches:
        options = [self.part(field)]
        while self.peek() == ("word", "OR"):
            self.tokens.pop(0)
            options.append(self.part(field))
        return lambda message: any(option(message) for option in options)

    def part(self, field: str | None) -> Matches:
        if not self.tokens:
            raise invalid("query: it ends where a search term, or a closing bracket, must follow")
        kind, value = self.tokens.pop(0)
        if (kind, value) == ("mark", "-"):
            inner = self.part(field)
            return lambda message: not inner(message)
        if (kind, value) == ("mark", "("):
            return self.all(field, ")")
        if (kind, value) == ("mark", "{"):
            options = []
            while self.peek() != ("mark", "}"):
                options.append(self.any(field))
            self.tokens.pop(0)
            return lambda message: any(option(message) for option in options)
        if kind == "mark" or (kind, value) in (("word", "AND"), ("word", "OR")):
            raise invalid(f"query: {value} stands where a search term must")
        if kind == "operator":
            if field:
                raise invalid(f"query: {value} stands inside {field}:")
            return self.part(value[:-1].lower())
        exact, value = kind == "exact", value.lstrip("+").strip('"') if kind == "exact" else value
        if field in (None, "subject") and self.peek() == ("word", "AROUND"):
            return self.around(field, value, exact)
        if exact and field in (None, "subject") and (near := re.fullmatch(r"(.+?)\s+AROUND\s+(\d{1,4})\s+(.+)", value)):
            return self.near(field, (near[1], exact), (near[3], exact), int(near[2]), ordered=True)
        return self.term(field, value, exact)

    def around(self, field: str | None, value: str, exact: bool) -> Matches:
        self.tokens.pop(0)
        if len(self.tokens) < 2 or not re.fullmatch(r"\d{1,4}", self.tokens[0][1]) or self.tokens[1][0] not in ("word", "exact"):
            raise invalid("query: AROUND must stand between two words, with a number after it")
        most, (kind, other) = int(self.tokens.pop(0)[1]), self.tokens.pop(0)
        return self.near(field, (value, exact), (other.lstrip("+").strip('"') if kind == "exact" else other, kind == "exact"), most, ordered=False)

    def near(self, field: str | None, one: tuple[str, bool], other: tuple[str, bool], most: int, ordered: bool) -> Matches:
        """Two words at most ``most`` words apart."""
        first, second = words(one[0]), words(other[0])
        return lambda message: any(
            (0 if ordered else -most) <= there - here <= most
            for text in self.app.texts(message, field) for here in places(first, text, one[1]) for there in places(second, text, other[1])
        )

    def term(self, field: str | None, value: str, exact: bool) -> Matches:
        """One word or phrase, or one operator's value."""
        if field in (None, "subject", "filename"):
            # A dash parts words as a space does.
            wanted = [words(value)] if exact else [words(piece) for piece in value.split("-")]
            return lambda message: all(any(places(piece, text, exact) for text in self.app.texts(message, field)) for piece in wanted if piece)
        if field in ("from", "to", "cc", "bcc"):
            return self.person(field, value, exact)
        if field in ("after", "newer", "before", "older"):
            midnight = self.day(field, value)
            return (lambda message: instant(message) >= midnight) if field in ("after", "newer") else (lambda message: instant(message) < midnight)
        if field in ("newer_than", "older_than"):
            midnight = self.ago(field, value)
            return (lambda message: instant(message) >= midnight) if field == "newer_than" else (lambda message: instant(message) < midnight)
        if field in ("size", "larger", "smaller"):
            if (found := re.fullmatch(r"(\d{1,15})([KM]?)B?", value, re.I)) is None:
                raise invalid(f"query: {field}:{value} is not a size, such as 1000000 or 10M")
            limit = int(found[1]) * {"": 1, "K": 2**10, "M": 2**20}[found[2].upper()]
            return {"size": lambda message: size(message) == limit, "larger": lambda message: size(message) > limit, "smaller": lambda message: size(message) < limit}[field]
        name = value.lower()
        if field == "deliveredto":
            return lambda message: name == self.app.email and "SENT" not in message["labels"]
        if field == "rfc822msgid":
            return lambda message: message_id(message["id"]).strip("<>") == value.strip("<>")
        if field == "list":
            return lambda message: False
        if field == "category":
            return self.category(name)
        if field == "has":
            return self.has(name)
        if field == "is":
            if name not in ("important", "starred", "unread", "read", "muted"):
                raise invalid(f"query: is:{value} is not one of is:important, is:starred, is:unread, is:read and is:muted")
            return lambda message: "UNREAD" not in message["labels"] if name == "read" else name.upper() in message["labels"]
        if field == "in" and name == "anywhere":
            self.trash = True
            return lambda message: True
        if field == "in" and name == "archive":
            return lambda message: not {"INBOX", "TRASH", "SENT", "DRAFT"} & set(message["labels"])
        if field in ("in", "label"):
            self.trash = self.trash or name == "trash"
            wanted = {label["id"] for label in self.app.labels.values() if re.sub(r"[ /]", "-", label["name"].lower()) == re.sub(r"[ /]", "-", name)}
            return lambda message: bool(wanted & set(message["labels"]))
        raise invalid(f"query: there is no search operator {field}: (to search for it as text, put it in quotation marks)")

    def person(self, field: str, value: str, exact: bool) -> Matches:
        """An address, its domain (@example.com) or what is before it (example@), or words of the name or the address."""
        wanted = self.app.email if value.lower() == "me" else value.lower()
        headers = ("to", "cc", "bcc") if field == "to" else (field,)

        def matches(message: dict) -> bool:
            people = [message["from"]] if field == "from" else [who for header in headers for who in message.get(header, [])]
            if "@" in wanted:
                addresses = [address(who).lower() for who in people]
                return any(who == wanted or wanted.startswith("@") and who.endswith(wanted) or wanted.endswith("@") and who.startswith(wanted) for who in addresses)
            return any(places(words(wanted), words(part), exact) for who in people for part in parseaddr(who))

        return matches

    def day(self, field: str, value: str) -> datetime:
        """The midnight a date names, or the second."""
        if re.fullmatch(r"\d{9,11}", value):
            return datetime.fromtimestamp(int(value), UTC)
        found = re.fullmatch(r"(\d{4})/(\d{1,2})/(\d{1,2})", value)
        order = (1, 2, 3)
        if found is None:
            found, order = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value), (3, 1, 2)
        try:
            return datetime(*(int(found[part]) for part in order), tzinfo=PST)
        except (TypeError, ValueError):
            raise invalid(f"query: {field}:{value} is not a date, such as {field}:2026/02/01") from None

    def ago(self, field: str, value: str) -> datetime:
        """Midnight so many days, months or years before the run's date."""
        if (found := re.fullmatch(r"(\d{1,4})([dmy])", value, re.I)) is None:
            raise invalid(f"query: {field}:{value} is not a duration in days, months or years, such as 2d, 3m or 1y")
        today, count, unit = self.app.today, int(found[1]), found[2].lower()
        try:
            if unit == "d":
                at = today - timedelta(days=count)
            else:
                months = today.year * 12 + today.month - 1 - count * (12 if unit == "y" else 1)
                year, month = months // 12, months % 12 + 1
                # The month's last day when it has no such day.
                at = date(year, month, min(today.day, calendar.monthrange(year, month)[1]))
            return datetime(at.year, at.month, at.day, tzinfo=PST)
        except (ValueError, OverflowError):
            raise invalid(f"query: {field}:{value} is too long ago") from None

    def category(self, name: str) -> Matches:
        if name == "primary":
            # A message in no other tab is in Primary.
            return lambda message: not set(TABS[1:]) & set(message["labels"])
        if (label := f"CATEGORY_{name.upper()}") not in TABS[1:] + UNSHOWN:
            raise invalid(f"query: category:{name} is not one of primary, social, promotions, updates, forums, reservations and purchases")
        return lambda message: label in message["labels"]

    def has(self, name: str) -> Matches:
        if name == "attachment":
            return lambda message: bool(message.get("attachments"))
        if name in ("userlabels", "nouserlabels"):
            return lambda message: any(label not in SYSTEM + UNSHOWN for label in message["labels"]) == (name == "userlabels")
        if name in STARS:
            # The one star there is unless others are set up.
            return lambda message: name == "yellow-star" and "STARRED" in message["labels"]
        if name not in LINKS:
            raise invalid(f"query: has:{name} is not something has: finds")
        return lambda message: re.search(LINKS[name], body(message) + message.get("html", "")) is not None


class Gmail(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        state = self.state
        if found := problem(DATA, state, "the data", DEFS):
            raise ValueError(found)
        # A draft is from this name and address.
        if not one_line(state["account"]["name"]) or not ADDRESS.fullmatch(state["account"]["email"]) or address("{name} <{email}>".format(**state["account"])) != state["account"]["email"]:
            raise ValueError(f"account: {state['account']} is not a name and an address")
        self.email = state["account"]["email"].lower()
        state.setdefault("drafts", [])
        state.setdefault("filters", [])
        # Every label there is, by its id.
        self.labels = {name: {"id": name, "name": name} for name in SYSTEM}
        for label in state["labels"]:
            if label["id"] in SYSTEM + UNSHOWN or label["name"].lower() in {known["name"].lower() for known in self.labels.values()} or label["id"] in self.labels:
                raise ValueError(f"the label {label['name']} ({label['id']}) has another's name or id")
            if not one_line(label["id"]) or not one_line(label["name"]):
                raise ValueError(f"label {label['id']!r}: its id and name must be one line")
            self.labels[label["id"]] = label
        everything = state["messages"] + state["drafts"]
        ids = [message["id"] for message in everything] + [draft["draft"] for draft in state["drafts"]] + [known["id"] for known in state["filters"]]
        if len(set(ids)) != len(ids) or not all([*ids, *(message["thread"] for message in everything), *(part for label in self.labels.values() for part in (label["id"], label["name"]))]):
            raise ValueError("two messages, drafts or filters have the same id, or an id or a label's name is empty")
        subjects = {}
        for message in state["messages"]:
            self.check_message(message)
            if self.email not in {address(who).lower() for who in (message["from"], *message["to"], *message.get("cc", []), *message.get("bcc", []))}:
                raise ValueError(f"message {message['id']} is neither from nor to {self.email}")
            if "DRAFT" in message["labels"] or ("SENT" in message["labels"]) != (address(message["from"]).lower() == self.email):
                raise ValueError(f"message {message['id']} must be labelled SENT exactly when it is from {self.email}, and DRAFT only in drafts")
            if subjects.setdefault(message["thread"], topic(message["subject"])) != topic(message["subject"]):
                raise ValueError(f"thread {message['thread']} has messages with different subjects")
        for draft in state["drafts"]:
            self.check_message(draft)
            if draft["labels"] != ["DRAFT"] or address(draft["from"]).lower() != self.email:
                raise ValueError(f"draft {draft['draft']} must have the one label DRAFT and be from {self.email}")
            if subjects.setdefault(draft["thread"], topic(draft["subject"])) != topic(draft["subject"]):
                raise ValueError(f"draft {draft['draft']} has another subject than its thread {draft['thread']}")
            if "replyTo" in draft and draft["replyTo"] not in {message["id"] for message in state["messages"]}:
                raise ValueError(f"draft {draft['draft']} replies to {draft['replyTo']}, which is no message")
        for known in state["filters"]:
            try:
                self.check_filter(known["criteria"], known["action"])
            except ToolError as error:
                raise ValueError(f"filter {known['id']}: {error}") from error

    def check_message(self, message: dict) -> None:
        name = message["id"]
        people = (message["from"], *message["to"], *message.get("cc", []), *message.get("bcc", []))
        if not all(map(one_line, (name, message["thread"], message.get("draft", ""), message["subject"], *people))):
            raise ValueError(f"message {name!r}: its ids, its subject and each name and address must be one line")
        for who in people:
            if not ADDRESS.fullmatch(address(who)):
                raise ValueError(f"message {name}: {who!r} is not an address")
        try:
            at = datetime.strptime(message["at"], "%Y-%m-%d %H:%M:%S" if message["at"].count(":") == 2 else "%Y-%m-%d %H:%M")
            instant(message)
        except (ValueError, KeyError, OSError, OverflowError) as error:
            raise ValueError(f"message {name}: at and zone must be a local date and time and an IANA zone, not {message['at']!r} and {message['zone']!r}") from error
        if at.date() > self.today:
            raise ValueError(f"message {name}: {message['at']} is after the run's date")
        if unknown := set(message["labels"]) - set(self.labels) - set(UNSHOWN):
            raise ValueError(f"message {name} has unknown labels {sorted(unknown)}")
        if len(set(message["labels"])) != len(message["labels"]) or len(set(TABS) & set(message["labels"])) > 1:
            raise ValueError(f"message {name} has a label twice, or is in two category tabs")
        if {"SPAM", "INBOX"} <= set(message["labels"]):
            raise ValueError(f"message {name} is both in spam and in the inbox")
        if any(item.get("size", 0) < 0 for item in message.get("attachments", [])):
            raise ValueError(f"message {name} has an attachment of a negative size")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The arguments as they are, once no object in them has a field its schema does not name."""
        if found := problem(TOOLS[tool["name"]], arguments, "arguments", TOOLS[tool["name"]].get("$defs", {})):
            raise invalid(found)
        return arguments

    def new_id(self, kind: str) -> str:
        return hashlib.sha256(f"{kind} {self.new_number()}".encode()).hexdigest()[:16]

    # ------------------------------------------------------------------------------------------------
    # Finding.

    def texts(self, message: dict, field: str | None) -> list[tuple[str, ...]]:
        """The texts a search looks in, each as its words: all of them, or the operator's."""
        names = [item["filename"] for item in message.get("attachments", [])]
        if field:
            return [words(text) for text in ([message["subject"]] if field == "subject" else names)]
        people = [part for who in (message["from"], *message["to"], *message.get("cc", []), *message.get("bcc", [])) for part in parseaddr(who)]
        return [words(text) for text in (message["subject"], body(message), *people, *names)]

    def message(self, message_id: str) -> dict:
        if any(draft["id"] == message_id for draft in self.state["drafts"]):
            raise invalid(f"message {message_id} is a draft, which this tool does not take")
        found = next((message for message in self.state["messages"] if message["id"] == message_id), None)
        if found is None:
            raise ToolError(f"NOT_FOUND: there is no message with the id {message_id}")
        return found

    def thread(self, thread_id: str) -> list[dict]:
        """The thread's messages, oldest first, its drafts left out."""
        found = sorted((message for message in self.state["messages"] if message["thread"] == thread_id), key=instant)
        if not found:
            raise ToolError(f"NOT_FOUND: there is no thread with the id {thread_id}")
        return found

    def draft(self, draft_id: str) -> dict:
        found = next((draft for draft in self.state["drafts"] if draft["draft"] == draft_id), None)
        if found is None:
            raise ToolError(f"NOT_FOUND: there is no draft with the id {draft_id}")
        return found

    def page(self, found: list, size: int, token: str, asked: str) -> tuple[list, str | None]:
        """A page of ``found`` and the next one's token, which is good only for the search it came from."""
        if size < 0:
            raise invalid(f"pageSize must not be negative: {size}")

        def token_at(start: int) -> str:
            return base64.urlsafe_b64encode(hashlib.sha256(f"{start}|{asked}".encode()).digest()[:18]).decode()

        start = 0
        if token:
            start = next((at for at in range(1, len(found)) if token_at(at) == token), None)
            if start is None:
                raise invalid("pageToken is not one this search returned")
        end = start + min(size or 20, 50)
        return found[start:end], token_at(end) if end < len(found) else None

    # ------------------------------------------------------------------------------------------------
    # Showing.

    def shown(self, message: dict, form: str) -> dict:
        """The connector's Message, or the message of its Draft, in a messageFormat."""
        if form == "RAW":
            if message.get("attachments"):
                raise invalid("RAW is only for messages without attachments; use PLAIN_TEXT or FULL_CONTENT")
            return {"id": message["id"], "raw": mime(message).as_bytes().decode()}
        people = {"sender": [message["from"]], "toRecipients": message["to"], "ccRecipients": message.get("cc", []), "bccRecipients": message.get("bcc", [])}
        named = {address(who): parseaddr(who)[0] for whos in people.values() for who in whos if parseaddr(who)[0]}
        fields = {
            "id": message["id"],
            **{field: [address(who) for who in whos] for field, whos in people.items()}, "sender": address(message["from"]),
            "addressDisplayNames": [{"emailAddress": email, "displayName": name} for email, name in named.items()],
            "date": instant(message).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "labelIds": [label for label in message["labels"] if label not in UNSHOWN],
            "viewUrl": view_url("all", message["id"]),
        }
        if form == "METADATA_ONLY":
            return full(fields | {"threadId": message["thread"], "sizeEstimate": size(message)})
        fields |= {"subject": message["subject"], "snippet": re.sub(r"\s+", " ", body(message)).strip()[:200]}
        if form == "MINIMAL":
            return full(fields)
        # The body is part 0, whatever parts it has of its own.
        attached = [
            {"id": hashlib.sha256(f"{message['id']} {part}".encode()).hexdigest()[:32], **item, "partId": str(part)} for part, item in enumerate(message.get("attachments", []), 1)
        ]
        fields |= {"plaintextBody": body(message), "attachmentIds": [item["id"] for item in attached]}
        fields["attachments"] = [full({key: value for key, value in item.items() if key != "size"}) for item in attached]
        return full(fields | ({"htmlBody": message.get("html")} if form == "FULL_CONTENT" else {}))

    def shown_draft(self, draft: dict, form: str) -> dict:
        """The connector's Draft."""
        fields = self.shown(draft, form)
        for field in ("addressDisplayNames", "attachmentIds", "attachments", "sizeEstimate"):
            fields.pop(field, None)
        return fields | {"id": draft["draft"], "messageId": draft["id"], "threadId": draft["thread"], "viewUrl": view_url("drafts", draft["id"])}

    def shown_label(self, label: dict) -> dict:
        """The connector's Label, with how much it is on."""
        held = [message for message in self.state["messages"] + self.state["drafts"] if label["id"] in message["labels"]]
        unread = [message for message in held if "UNREAD" in message["labels"]]
        return full({
            "labelId": label["id"], **{key: value for key, value in label.items() if key != "id"}, "labelType": "SYSTEM" if label["id"] in SYSTEM else "USER",
            "messagesTotal": len(held), "messagesUnread": len(unread),
            "threadsTotal": len({message["thread"] for message in held}), "threadsUnread": len({message["thread"] for message in unread}),
        })

    # ------------------------------------------------------------------------------------------------
    # The tools that read.

    def search_threads(self, query="", pageSize=0, pageToken="", includeTrash=False, view="THREAD_VIEW_UNSPECIFIED"):
        search = Query(query, self)
        found = {}
        for message in self.state["messages"]:
            if "SPAM" not in message["labels"] and ("TRASH" not in message["labels"] or includeTrash or search.trash) and search.matches(message):
                found[message["thread"]] = max(found.get(message["thread"], instant(message)), instant(message))
        threads, token = self.page(sorted(sorted(found), key=found.get, reverse=True), pageSize, pageToken, f"{query}|{includeTrash}")
        return full({"threads": [self.found_thread(thread, view) for thread in threads], "nextPageToken": token, "resultCountEstimate": str(len(found)) if threads else ""})

    def found_thread(self, thread_id: str, view: str) -> dict:
        if view == "THREAD_VIEW_IDS_ONLY":
            return {"id": thread_id}
        messages = [message for message in self.thread(thread_id) if "SPAM" not in message["labels"]]
        latest = messages[-1:] if view == "THREAD_VIEW_SUMMARY" else messages[-5:]
        shown = [self.shown(message, "MINIMAL") for message in latest]
        if view == "THREAD_VIEW_METADATA_ONLY":
            shown = [{key: value for key, value in message.items() if key not in ("subject", "snippet")} for message in shown]
        return {"id": thread_id, "messageCount": len(messages), "viewUrl": view_url("all", thread_id), "messages": shown}

    def get_thread(self, threadId, messageFormat="PLAIN_TEXT"):
        messages = [message for message in self.thread(threadId) if "SPAM" not in message["labels"]]
        if not messages:
            raise ToolError(f"NOT_FOUND: there is no thread with the id {threadId}")
        return {"id": threadId, "messageCount": len(messages), "viewUrl": view_url("all", threadId), "messages": [self.shown(message, messageFormat) for message in messages]}

    def get_message(self, messageId, messageFormat="PLAIN_TEXT"):
        message = self.message(messageId)
        if "SPAM" in message["labels"]:
            raise ToolError(f"NOT_FOUND: there is no message with the id {messageId}")
        return self.shown(message, messageFormat)

    def list_labels(self):
        return {"labels": [self.shown_label(label) for label in self.labels.values()]}

    def list_drafts(self, query="", pageSize=0, pageToken="", view="DRAFT_VIEW_UNSPECIFIED"):
        search = Query(query, self)
        found = sorted((draft for draft in self.state["drafts"] if search.matches(draft)), key=instant, reverse=True)
        drafts, token = self.page(found, pageSize, pageToken, query)
        fields = ["id", "threadId", "toRecipients", "ccRecipients", "bccRecipients", "date", *(["subject", "plaintextBody"] if view == "DRAFT_VIEW_FULL" else [])]
        shown = [self.shown_draft(draft, "PLAIN_TEXT") for draft in drafts]
        return full({"drafts": [{field: draft[field] for field in fields if field in draft} for draft in shown], "nextPageToken": token})

    def get_draft(self, draftId, messageFormat="PLAIN_TEXT"):
        return self.shown_draft(self.draft(draftId), messageFormat)

    def list_filters(self, pageSize=0, pageToken=""):
        filters, token = self.page(self.state["filters"], pageSize, pageToken, "filters")
        return full({"filters": filters, "nextPageToken": token})

    # ------------------------------------------------------------------------------------------------
    # The tools that write drafts.

    def recipients(self, **fields: list[str]) -> dict:
        """The recipients given, each a plain address."""
        for field, people in fields.items():
            if refused := [who for who in people if not ADDRESS.fullmatch(who)]:
                raise invalid(f"{field}: {refused[0]!r} is not a plain email address, such as user@example.com")
        return full(fields)

    def attached(self, attachments: list[dict]) -> list[dict]:
        """The attachments as the data keeps them: without their contents, which no tool returns."""
        kept = []
        for item in attachments:
            try:
                content = base64.b64decode(item["content"], validate=True)
            except ValueError:
                raise invalid("attachments: content must be base64") from None
            kept.append({"filename": item.get("filename", ""), "mimeType": item.get("mimeType", "application/octet-stream"), "size": len(content)})
        if sum(item["size"] for item in kept) > MOST_ATTACHED:
            raise invalid("attachments: their combined size cannot exceed 25MB")
        return kept

    def written(self, body: str, html_body: str, attachments: list[dict]) -> dict:
        """The bodies given, the HTML without the images that are no inline attachment."""

        def image(found: re.Match) -> str:
            named = re.search(r"""\bsrc\s*=\s*["']cid:att(\d{1,4})["']""", found[0], re.I)
            return found[0] if named and int(named[1]) < len(attachments) and attachments[int(named[1])].get("inline") else ""

        return full({"text": body, "html": re.sub(r"<img\b[^>]*>", image, html_body, flags=re.I)})

    def saved(self, draft: dict) -> dict:
        return {"id": draft["draft"], "threadId": draft["thread"], "viewUrl": view_url("drafts", draft["id"])}

    def create_draft(self, to=(), cc=(), bcc=(), subject="", body="", htmlBody="", attachments=(), replyToMessageId="", includeSignature=False):
        fields = self.recipients(to=to, cc=cc, bcc=bcc)
        bodies, kept = self.written(body, htmlBody, attachments), self.attached(attachments)
        if not one_line(subject):
            raise invalid("subject: must be one line")
        original = self.message(replyToMessageId) if replyToMessageId else None
        if original:
            bodies = self.quoted(bodies, original)
            subject = subject or f"Re: {topic(original['subject'])}"
        message_id = self.new_id("message")
        account = self.state["account"]
        draft = {
            "draft": f"r{self.new_id('draft')}", "id": message_id, "thread": message_id, "at": f"{self.today} 00:00:00", "zone": "UTC", "from": f"{account['name']} <{account['email']}>",
            "to": [], **fields, "subject": subject, **bodies, "labels": ["DRAFT"], **full({"attachments": kept, "replyTo": replyToMessageId}),
        }
        draft["thread"] = self.place(draft)
        self.state["drafts"].append(draft)
        return self.saved(draft)

    def place(self, draft: dict) -> str:
        """The draft's thread: its original's, or else its own, as long as the subjects there match, and otherwise a new one."""
        original = [self.message(draft["replyTo"])["thread"]] if "replyTo" in draft else []
        others = [message for message in self.state["messages"] + self.state["drafts"] if message is not draft]
        return next(thread for thread in (*original, draft["thread"], draft["id"]) if all(topic(other["subject"]) == topic(draft["subject"]) for other in others if other["thread"] == thread))

    def quoted(self, bodies: dict, original: dict) -> dict:
        """A reply's bodies, the original's after each."""
        said = f"On {original['at']}, {original['from']} wrote:"
        lines = "\n".join(f"> {line}".rstrip() for line in body(original).rstrip("\n").split("\n"))
        after = {} if "html" in bodies and "text" not in bodies else {"text": f"{bodies.get('text', '')}\n\n{said}\n{lines}\n"}
        if "html" in bodies:
            source = original.get("html", f"<pre>{html.escape(body(original))}</pre>")
            after["html"] = f"{bodies['html']}<br><div>{html.escape(said)}</div><blockquote>{source}</blockquote>"
        return after

    def update_draft(self, draftId, to=(), cc=(), bcc=(), subject="", body="", htmlBody="", attachments=()):
        draft = self.draft(draftId)
        fields = self.recipients(to=to, cc=cc, bcc=bcc) | full({"subject": subject})
        bodies, kept = self.written(body, htmlBody, attachments), self.attached(attachments)
        if not one_line(subject):
            raise invalid("subject: must be one line")
        for key in ("attachments", *(("text", "html") if bodies else ())):
            draft.pop(key, None)
        draft |= fields | bodies | full({"attachments": kept}) | {"id": self.new_id("message"), "at": f"{self.today} 00:00:00", "zone": "UTC"}
        draft["thread"] = self.place(draft)
        return self.saved(draft)

    # ------------------------------------------------------------------------------------------------
    # The tools that label.

    def settable(self, label_ids: list[str], refused: set[str], field: str = "labelIds") -> list[str]:
        """The label ids given, each one that can be put on a message or taken off."""
        for label in label_ids:
            if label not in self.labels:
                raise invalid(f"{field}: there is no label with the id {label}; list_labels gives the ids")
            if label in refused | {"SENT", "DRAFT", "CHAT"}:
                raise invalid(f"{field}: {label} cannot be set or removed with this tool")
        return label_ids

    def relabel(self, message: dict, add: list[str], remove: list[str]) -> None:
        if "INBOX" in add and "SPAM" in message["labels"]:
            raise invalid(f"message {message['id']} is in spam, so it cannot be put in the inbox")
        # A message is in one tab: a new one takes the old one's place, and without any it is in Primary.
        if tab := next((label for label in reversed(add) if label in TABS), None):
            remove = [*remove, *(label for label in TABS if label != tab)]
            add = [label for label in add if label not in TABS or label == tab]
        elif set(remove) & set(TABS[1:]) & set(message["labels"]):
            add = [*add, TABS[0]]
        kept = [label for label in message["labels"] if label not in remove]
        message["labels"] = kept + [label for label in dict.fromkeys(add) if label not in kept]

    def change_labels(self, messages: list[dict], label_ids: list[str], adding: bool) -> dict:
        if not label_ids:
            raise invalid("labelIds: at least one label is required")
        labels = self.settable(label_ids, {"TRASH", "SPAM"} if adding else {"SPAM"})
        for message in messages:
            self.relabel(message, labels if adding else [], [] if adding else labels)
        return {}

    def label_thread(self, threadId, labelIds):
        return self.change_labels(self.thread(threadId), labelIds, adding=True)

    def unlabel_thread(self, threadId, labelIds):
        return self.change_labels(self.thread(threadId), labelIds, adding=False)

    def label_message(self, messageId, labelIds):
        return self.change_labels([self.message(messageId)], labelIds, adding=True)

    def unlabel_message(self, messageId, labelIds):
        return self.change_labels([self.message(messageId)], labelIds, adding=False)

    def update_message_labels(self, messageId, addLabelIds=(), removeLabelIds=()):
        message = self.message(messageId)
        if not addLabelIds and not removeLabelIds:
            raise invalid("at least one of addLabelIds and removeLabelIds is required")
        if both := set(addLabelIds) & set(removeLabelIds):
            raise invalid(f"{sorted(both)[0]} is both in addLabelIds and in removeLabelIds")
        self.relabel(message, self.settable(addLabelIds, {"TRASH", "SPAM"}, "addLabelIds"), self.settable(removeLabelIds, {"TRASH", "SPAM"}, "removeLabelIds"))
        return full({"messageId": messageId, "labelIds": self.shown(message, "METADATA_ONLY").get("labelIds")})

    def untrash_thread(self, threadId):
        for message in self.thread(threadId):
            self.relabel(message, [], ["TRASH"])
        return {}

    def untrash_message(self, messageId):
        self.relabel(self.message(messageId), [], ["TRASH"])
        return {}

    def mark_thread_spam(self, threadId):
        for message in self.thread(threadId):
            self.relabel(message, ["SPAM"], ["INBOX"])
        return {}

    def mark_message_spam(self, messageId):
        self.relabel(self.message(messageId), ["SPAM"], ["INBOX"])
        return {}

    def trash_thread(self, threadId):
        raise ToolError(UNAPPROVED)

    def trash_message(self, messageId):
        raise ToolError(UNAPPROVED)

    def unmark_thread_spam(self, threadId):
        raise ToolError(UNAPPROVED)

    def unmark_message_spam(self, messageId):
        raise ToolError(UNAPPROVED)

    # ------------------------------------------------------------------------------------------------
    # The tools for labels and filters themselves.

    def new_name(self, name: str, label_id: str | None = None) -> str:
        """A name for the label ``label_id``, or for a new one."""
        if not one_line(name) or any(not part.strip() for part in name.split("/")):
            raise invalid(f"Invalid label name: {name!r}")
        if taken := next((label for label in self.labels.values() if label["name"].lower() == name.lower() and label["id"] != label_id), None):
            raise invalid(f"Invalid label name: {name!r} is reserved") if taken["id"] in SYSTEM else ToolError(f"ALREADY_EXISTS: there is a label named {taken['name']}")
        return name

    def look(self, color: dict | None, preset: str, in_list: str, on_messages: str) -> dict:
        """How a label is shown, as far as it was given: the preset rather than the deprecated color."""
        look = {"labelListVisibility": in_list, "messageListVisibility": on_messages, "colorPreset": preset}
        look = {key: value for key, value in look.items() if value and not value.endswith("_UNSPECIFIED")}
        return look | ({"color": color, "colorPreset": "LABEL_COLOR_PRESET_UNSPECIFIED"} if color and "colorPreset" not in look else {})

    def create_label(self, displayName, autoCreateParentLabels=True, color=None, colorPreset="", labelListVisibility="", messageListVisibility=""):
        shown = {"labelListVisibility": "LABEL_SHOW", "messageListVisibility": "SHOW"}
        self.new_name(displayName)
        parts = displayName.split("/")
        for parent in ("/".join(parts[:depth]) for depth in range(1, len(parts)) if autoCreateParentLabels):
            if parent.lower() not in {label["name"].lower() for label in self.labels.values()}:
                self.add_label({"name": parent, **shown})
        return self.shown_label(self.add_label({"name": displayName, **shown, **self.look(color, colorPreset, labelListVisibility, messageListVisibility)}))

    def add_label(self, fields: dict) -> dict:
        label_id = next(name for name in iter(lambda: f"Label_{self.new_number()}", None) if name not in self.labels)
        self.labels[label_id] = label = {"id": label_id, **fields}
        self.state["labels"].append(label)
        return label

    def update_label(self, labelId, displayName="", color=None, colorPreset="", labelListVisibility="", messageListVisibility=""):
        if labelId not in self.labels:
            raise ToolError(f"NOT_FOUND: there is no label with the id {labelId}")
        if labelId in SYSTEM:
            raise invalid(f"{labelId} is a system label, which cannot be modified")
        label, look = self.labels[labelId], self.look(color, colorPreset, labelListVisibility, messageListVisibility)
        if displayName:
            label["name"] = self.new_name(displayName, labelId)
        if "colorPreset" in look:
            label.pop("color", None)
        label |= look
        return self.shown_label(label)

    def check_filter(self, criteria: dict, action: dict) -> None:
        add, remove = action.get("addLabelIds", []), action.get("removeLabelIds", [])
        if not full(criteria) or not add and not remove:
            raise invalid("a filter needs at least one criterion and one label to add or remove")
        if criteria.get("query") and (criteria.get("containWords") or criteria.get("doesNotContainWords")):
            raise invalid("criteria: query cannot be set together with containWords or doesNotContainWords")
        if ("size" in criteria) != (criteria.get("sizeComparison", "SIZE_COMPARISON_UNSPECIFIED") != "SIZE_COMPARISON_UNSPECIFIED"):
            raise invalid("criteria: size and sizeComparison must be specified together")
        if criteria.get("size", 0) < 0:
            raise invalid("criteria: size must not be negative")
        if both := next((field for field in ("from", "to") if "<" in criteria.get(field, "")), None):
            raise invalid(f"criteria: {both} must be a display name or an email address, not both")
        Query(criteria.get("query", ""), self)
        self.settable([label for label in [*add, *remove] if label not in ("TRASH", "SPAM")], set(), "action")
        if len([label for label in add if label not in SYSTEM]) > 1 or len(set(add) & set(TABS)) > 1:
            raise invalid("action: a filter can add at most one user label and one CATEGORY_* label")

    def create_filter(self, criteria, action):
        self.check_filter(criteria, action)
        if "TRASH" in action.get("addLabelIds", []) or {"INBOX", "SPAM"} & set(action.get("removeLabelIds", [])):
            raise ToolError(UNAPPROVED)
        made = next((known for known in self.state["filters"] if (known["criteria"], known["action"]) == (criteria, action)), None)
        if made is None:
            made = {"id": self.new_id("filter"), "criteria": criteria, "action": action}
            self.state["filters"].append(made)
        return made
