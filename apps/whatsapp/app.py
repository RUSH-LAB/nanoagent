"""WhatsApp, through the connector whatsapp-mcp.

The tools, their schemas (connector.json, its tools/list), what they return and their errors are those of
https://github.com/verygoodplugins/whatsapp-mcp at v0.8.0, commit aa8aba5 (whatsapp-mcp-server/main.py, whatsapp.py and
transcription.py, whatsapp-bridge/main.go; MIT, see LICENSE), linked to a person's own account. It is not Meta's own
server, which needs an account and manages businesses, not chats. Left out are send_file, send_audio_message and
download_media, whose files are on the connector's own disk, and view_media, which returns an image. Where the connector
does less than its descriptions say, so does this one:

  * times are compared as texts, in the person's zone: the offset of an ``after`` or ``before`` is ignored;
  * a search finds the exact text anywhere in a message, in any case for a to z only; accents count;
  * a chat the connector starts has no name in list_messages, and a reaction it sends is in no list;
  * a failed send, reaction or mark is an ordinary answer whose ``success`` is false.

What WhatsApp itself refuses is in the words of the bridge's library, https://github.com/tulir/whatsmeow at 64f7de6
(errors.go, send.go). A person has one reaction on a message, which another replaces: faq.whatsapp.com/424198503229937.

Where neither documents anything, the choice made here is this:

  * now is the start of the run's date in ``zone``, the time of all that is sent in the run;
  * messages of the same second are in the data's order, what was sent last after them, also around a message, where the
    connector leaves them out;
  * what the connector would pass on and call a success though it is wrong is refused, in words of our own: a reply to a
    message that is not in the chat, with another author or text, or in a group without its author; a quote without its
    message's id; a mention that is not in the text or of a number not on WhatsApp; a reaction to a message that is not
    there, that from_me or sender_jid contradicts, that is not one emoji, or taken back where there is none; an unknown
    sort_by;
  * a reply's author may be a bare number, as list_messages gives it;
  * a mention of someone outside the group is accepted: the data holds no members;
  * a message to a hidden number, a channel or a broadcast list (@lid, @newsletter, @broadcast) is refused by name;
  * voice notes are transcribed with MODEL, without a mistake; the answer for a message that is no audio leaves out its file;
  * a list comes as one JSON text, {"result": [...]}, not as one text for each of its items.

The data file: ``user``, the person's number with its country code and no +; ``zone``, their IANA time zone; ``contacts``
[{number}], each with at least one of ``name`` (the address book's), ``push_name`` (the one they chose) and
``business_name``; maybe ``others``, numbers on WhatsApp the account has no name for; and ``chats`` [{jid, messages}], a
jid being <number>@s.whatsapp.net or <group id>@g.us, a group with its ``name``, and maybe with ``last_read``, a local time.
Messages are in order of time: {id, at, from, text}, ``at`` local to ``zone`` (2026-12-21T09:14:05) and ``from`` a number;
maybe with ``reply_to``, an earlier message's id, and ``media``, a MEDIA, whose caption the text is. An audio has no text,
maybe a ``transcript``, what is said in it. A reaction is a message with ``reaction_to``, whose text is the emoji, or empty
when it was taken back.

What calls leave in it: a sent message has, instead of ``at``, its ``number``, and maybe ``quoted_content`` and
``mentions``, numbers; ``reacted`` on a message is the reaction sent to it, empty when it took back one of the data's;
``transcribed`` marks an audio whose transcript is now its text. Such data loads again, as a verifier's expected state does.
"""

import json
import re
import zoneinfo
from datetime import UTC, datetime, time
from typing import Any

from apps import App, ToolError, problem

PERSON, GROUP = "s.whatsapp.net", "g.us"
MEDIA = ("image", "video", "audio", "document", "sticker")
MODEL = "ggml-large-v3-turbo"
LABEL = f"[transcript (whisper {MODEL})] "
NUMBER = re.compile(r"[1-9]\d{6,14}", re.ASCII)
GROUP_ID = re.compile(r"\d{16,20}|\d{7,15}-\d{10}", re.ASCII)
MESSAGE_ID = re.compile(r"[0-9A-Za-z._-]+", re.ASCII)
LOCAL_TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", re.ASCII)
RFC3339 = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|[+-]\d\d:\d\d)", re.ASCII)
# The pictures of Unicode's emoji-test.txt, version 18: each one below U+1F300, and the blocks of pictures from there on.
PICTURE = "[©®‼⁉™ℹ↔-↙↩↪⌚⌛⌨⏏⏩-⏳⏸-⏺Ⓜ▪▫▶◀◻-◾☀-☄☎☑☔☕☘☝☠☢☣☦☪☮☯☸-☺♀♂♈-♓♟♠♣♥♦♨♻♾♿⚒-⚗⚙⚛⚜⚠⚡⚧⚪⚫⚰⚱⚽⚾⛄⛅⛈⛎⛏⛑⛓⛔⛩⛪⛰-⛵⛷-⛺⛽✂✅✈-✍✏✒✔✖✝✡✨✳✴❄❇❌❎❓-❕❗❣❤➕-➗➡➰➿⤴⤵⬅-⬇⬛⬜⭐⭕〰〽㊗㊙🀄🃏🅰🅱🅾🅿🆎🆑-🆚🈁🈂🈚🈯🈲-🈺🉐🉑\U0001f300-\U0001f3fa\U0001f400-\U0001faff](?:\ufe0f|[\U0001f3fb-\U0001f3ff])?"
LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def data_schema() -> dict:
    text, texts = {"type": "string"}, {"type": "array", "items": {"type": "string"}}

    def listed(required: dict, **optional: dict) -> dict:
        return {"type": "array", "items": {"type": "object", "properties": required | optional, "required": list(required), "additionalProperties": False}}

    message = listed(
        {"id": text, "from": text, "text": text}, at=text, number={"type": "integer"}, reply_to=text, media={"enum": list(MEDIA)}, transcript=text,
        reaction_to=text, quoted_content=text, mentions=texts, reacted=text, transcribed={"enum": [True]},
    )
    contacts = listed({"number": text}, name=text, push_name=text, business_name=text)
    chats = listed({"jid": text, "messages": message}, name=text, last_read=text)
    properties = {"user": text, "zone": text, "contacts": contacts, "chats": chats}
    return {"type": "object", "properties": properties | {"others": texts}, "required": list(properties), "additionalProperties": False}


DATA = data_schema()


def lower(text: str) -> str:
    """SQLite's LOWER, which knows a to z only."""
    return text.translate(LOWER)


def like(pattern: str, text: str) -> bool:
    """SQLite's ``text LIKE '%pattern%'``: % is any text and _ any character."""
    parts = [re.escape(part).replace("_", ".") for part in pattern.split("%") if part]
    return re.match("".join(f"(?>.*?{part})" for part in parts), text, re.ASCII | re.IGNORECASE | re.DOTALL) is not None


def quoted(value: str) -> str:
    """A text as Go's %q writes it."""
    return json.dumps(value, ensure_ascii=False)


def failed(message: str) -> dict:
    return {"success": False, "message": message}


def refused(message: str) -> dict:
    """The bridge refused the request itself (HTTP 400)."""
    return failed(f"Error: HTTP 400 - {message}\n")


def unsent(body: dict) -> dict:
    """The bridge could not do what was asked (HTTP 500), its answer as Go's json.Encoder writes it."""
    text = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
    for mark in "&<>\u2028\u2029":
        text = text.replace(mark, f"\\u{ord(mark):04x}")
    return failed(f"Error: HTTP 500 - {text}\n")


def is_emoji(text: str) -> bool:
    """Whether the text is one emoji: a picture, maybe with a skin tone, or several joined into one; a flag; or a keycap."""
    return re.fullmatch(f"{PICTURE}(\u200d{PICTURE})*|[\U0001f1e6-\U0001f1ff]{{2}}|[0-9#*]\ufe0f?\u20e3|\U0001f3f4[\U000e0061-\U000e007a]+\U000e007f", text) is not None


def sqlite_integer(number: int, tool: str) -> int:
    if not -(2**63) <= number < 2**63:
        raise ToolError(f"Error executing tool {tool}: Python int too large to convert to SQLite INTEGER")
    return number


def first(items: list, count: int) -> list:
    """SQLite's LIMIT: a negative one is none."""
    return items if count < 0 else items[:count]


def is_reaction(message: dict) -> bool:
    return "reaction_to" in message


class WhatsApp(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        state = self.state
        if wrong := problem(DATA, state, "the data", {}):
            raise ValueError(wrong)

        def need(right: Any, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        try:
            self.zone = zoneinfo.ZoneInfo(state["zone"])
        except (OSError, ValueError, zoneinfo.ZoneInfoNotFoundError) as error:
            raise ValueError(f"{state['zone']!r} is not an IANA time zone") from error
        # Through UTC: where the clocks skip midnight, the day starts at their first time after it.
        self.now = datetime.combine(self.today, time(), self.zone).astimezone(UTC).astimezone(self.zone)

        def moment(text: str) -> datetime:
            need(LOCAL_TIME.fullmatch(text), f"{text!r} is not a local time such as 2026-12-21T09:14:05")
            at = datetime.fromisoformat(text).replace(tzinfo=self.zone)
            need(at.year >= 2009, f"{text} is before WhatsApp")
            need(at.astimezone(UTC).astimezone(self.zone).replace(tzinfo=None) == at.replace(tzinfo=None), f"the clocks of {state['zone']} skip {text}")
            need(at.astimezone(UTC) < self.now.astimezone(UTC), f"{text} is not before the run's date")
            return at

        self.contacts = {contact["number"]: contact for contact in state["contacts"]}
        numbers = [state["user"], *(contact["number"] for contact in state["contacts"]), *state.get("others", [])]
        for number in numbers:
            need(NUMBER.fullmatch(number), f"{number!r} is not a number with its country code and no +")
        need(len(set(numbers)) == len(numbers), "a number is twice in user, contacts and others")
        self.people = set(numbers)
        for contact in state["contacts"]:
            names = [contact[kind] for kind in ("name", "push_name", "business_name") if kind in contact]
            need(names, f"the contact {contact['number']} has no name: it belongs in others")
            need(all(name.strip() and not name.replace("+", "").isdigit() for name in names), f"a name of the contact {contact['number']} is empty or a number")

        # The chats by jid, their last message by it, the messages by id with their chat, and all that is listed, oldest first.
        self.chats, self.last, self.messages = {}, {}, {}
        listed, sent = [], []
        for place, chat in enumerate(state["chats"]):
            jid, messages = chat["jid"], chat["messages"]
            user, _, server = jid.partition("@")
            group = server == GROUP
            need(user in self.people if server == PERSON else group and GROUP_ID.fullmatch(user), f"{jid!r} is not the jid of a group, or of a person in the data")
            need(jid not in self.chats, f"two chats are {jid}")
            need(chat["name"].strip() if group and "name" in chat else not group and "name" not in chat, f"{jid}: a group has a name, and a person's is in contacts")
            need(any(not is_reaction(message) for message in messages), f"{jid} has no messages")
            self.chats[jid] = chat
            if "last_read" in chat:
                moment(chat["last_read"])
            before, numbered, reactions = None, 0, {}
            for message in messages:
                name, author, text, number = message["id"], message["from"], message["text"], message.get("number")
                need(name not in self.messages, f"two messages have the id {name}")
                need(author in (self.people if group else (user, state["user"])), f"{name}: {author} is not in the chat {jid}, or not in the data")
                need(("at" in message) != ("number" in message), f"{name} needs either at or, when it was sent in the run, number")
                if number is None:
                    need(MESSAGE_ID.fullmatch(name) and not name.startswith("3EB00000"), f"{name!r} is not an id, or is one of those of messages sent in the run")
                    need(not numbered, f"{name} is after a message sent in the run")
                    need(not {"quoted_content", "mentions"} & set(message), f"{name}: quoted_content and mentions are of messages sent in the run")
                    at = moment(message["at"])
                    need(before is None or before <= at, f"{name} is not in order of time")
                    before = at
                else:
                    need(name == self.sent_id(number), f"{name} is not the id of the message sent as number {number}")
                    need(number > numbered and author == state["user"] and text, f"{name} was not sent in the run, or is out of order")
                    need(not {"media", "reaction_to"} & set(message), f"{name}: no call sends media or lists a reaction")
                    need("quoted_content" not in message or message["quoted_content"] and message["quoted_content"] == self.content(self.messages.get(message.get("reply_to"), (None, {"text": ""}))[1]), f"{name}: quoted_content is not the text of the message it answers")
                    if wrong := self.mention_problem(message.get("mentions", []), text):
                        raise ValueError(f"{name}: {wrong}")
                    need(message.get("mentions") != [], f"{name} has an empty list of mentions")
                    at, numbered = self.now, number
                    sent.append(number)
                for link in ("reply_to", "reaction_to"):
                    if link in message:
                        target = self.messages.get(message[link])
                        need(target and target[0] is chat and not is_reaction(target[1]), f"{name}: {message[link]!r} is not an earlier message of its chat")
                media = message.get("media")
                if is_reaction(message):
                    need(not {"reply_to", "media", "transcript", "reacted", "transcribed"} & set(message), f"{name} is a reaction and more")
                    key = (message["reaction_to"], author)
                    need(is_emoji(text) if text else reactions.get(key), f"{name}: {text!r} is not one emoji, or there is no reaction to take back")
                    reactions[key] = text
                need(text or media or is_reaction(message), f"{name} is empty")
                need(not text or media not in ("audio", "sticker"), f"{name}: {media} has no caption")
                need(media == "audio" or "transcript" not in message, f"{name} is no audio, but has a transcript")
                need(message.get("transcript", "-").split() and ("transcript" in message or "transcribed" not in message), f"{name} has no words in its transcript")
                self.messages[name] = (chat, message)
                listed.append((self.stamp(at), number or 0, place, len(listed), message))
            self.last[jid] = next(message for message in reversed(messages) if not is_reaction(message))
            for message in messages:
                if "reacted" in message:
                    need(is_emoji(message["reacted"]) if message["reacted"] else reactions.get((message["id"], state["user"])), f"{message['id']}: reacted is not one emoji, or there was no reaction to take back")
                    need(message["reacted"] != reactions.get((message["id"], state["user"])), f"{message['id']}: reacted is the reaction it has already")
        need(len(set(sent)) == len(sent), "two messages sent in the run have the same number")
        self.newest_number = max(sent, default=0)
        self.listed = [message for *_, message in sorted(listed, key=lambda item: item[:4])]

    def sent_id(self, number: int) -> str:
        """The id of a message sent in the run, in the form of whatsmeow's."""
        return f"3EB0{number:018X}"

    def stamp(self, at: datetime) -> str:
        """A time as the bridge stores it: local, with its offset."""
        return at.isoformat(" ")

    def time_of(self, message: dict) -> datetime:
        return datetime.fromisoformat(message["at"]).replace(tzinfo=self.zone) if "at" in message else self.now

    def mention_problem(self, numbers: list[str], text: str) -> str | None:
        for number in numbers:
            if number not in self.people:
                return f"the mentioned {quoted(number)} is not on WhatsApp"
            if not re.search(rf"@{number}(?!\d)", text):
                return f"the message mentions {number} but does not contain @{number}"
        return None

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The connector's library reads a number, a boolean and a list written as texts, 5.0 as 5, and 0 and 1 as booleans."""

        def read(schema: dict[str, Any], value: Any) -> Any:
            if schema.get("type") == "integer":
                if isinstance(value, str) and re.fullmatch(r"\s*[+-]?\d{1,300}(\.0+)?\s*", value, re.ASCII):
                    return int(value.partition(".")[0])
                return int(value) if isinstance(value, bool | float) and value.is_integer() else value
            if schema.get("type") == "boolean":
                word = value.lower() if isinstance(value, str) else str(int(value)) if value in (0, 1) else ""
                return True if word in ("1", "true", "t", "yes", "y", "on") else False if word in ("0", "false", "f", "no", "n", "off") else value
            if isinstance(value, str) and any(option.get("type") == "array" for option in (schema, *schema.get("anyOf", []))):
                try:
                    return json.loads(value)
                except (ValueError, RecursionError):
                    return value
            return value

        known = tool["inputSchema"]["properties"]
        return {key: read(known.get(key, {}), value) for key, value in arguments.items()}

    # ------------------------------------------------------------------------------------------------
    # What the connector shows of it.

    def contact_name(self, number: str) -> str | None:
        contact = self.contacts.get(number, {})
        return contact.get("name") or contact.get("push_name") or contact.get("business_name")

    def stored_name(self, chat: dict) -> str:
        """The name the bridge keeps with a chat: none when it started the chat itself."""
        user, _, server = chat["jid"].partition("@")
        if server == GROUP:
            return chat["name"]
        return "" if "number" in chat["messages"][0] else self.contact_name(user) or user

    def display_name(self, chat: dict) -> str:
        user, _, server = chat["jid"].partition("@")
        return self.stored_name(chat) if server == GROUP else self.contact_name(user) or self.stored_name(chat)

    def sender_name(self, jid: str) -> str:
        """The name of a person, or the jid when none is known (get_sender_name)."""
        user, _, server = jid.partition("@")
        chat = self.chats.get(jid) or next((chat for chat in self.state["chats"] if chat["jid"].partition("@")[0] == user), None)
        if chat and (name := self.stored_name(chat)) and not name.replace("+", "").isdigit():
            return name
        return (self.contact_name(user) if server in ("", PERSON) else None) or jid

    def content(self, message: dict) -> str:
        return LABEL + " ".join(message["transcript"].split()) if "transcribed" in message else message["text"]

    def shown(self, message: dict, links: bool = True) -> dict:
        """A message as the tools return it; ``links`` false leaves out what it answers."""
        chat, sender = self.messages[message["id"]][0], message["from"]
        mine = sender == self.state["user"]
        name = "Me" if mine else self.sender_name(sender)
        return {
            "id": message["id"], "timestamp": self.time_of(message).isoformat(), "sender_jid": sender, "sender_phone": sender, "sender_name": name,
            "sender_display": name if name in ("Me", sender) else f"{name} ({sender})", "content": self.content(message), "is_from_me": int(mine),
            "chat_jid": chat["jid"], "chat_name": self.stored_name(chat), "media_type": "reaction" if is_reaction(message) else message.get("media", ""),
            "reaction_to_message_id": message.get("reaction_to") if links else None, "quoted_message_id": message.get("reply_to") if links else None,
        }

    def shown_chat(self, chat: dict, with_last: bool = True) -> dict:
        last = self.last[chat["jid"]]
        at, mine = self.time_of(last), last["from"] == self.state["user"]
        read = datetime.fromisoformat(chat["last_read"]).replace(tzinfo=self.zone) if "last_read" in chat else None
        return {
            "jid": chat["jid"], "name": self.display_name(chat), "is_group": chat["jid"].endswith(f"@{GROUP}"), "last_message_time": at.isoformat(),
            "last_message": self.content(last) if with_last else None, "last_sender": last["from"] if with_last else None, "last_is_from_me": int(mine),
            "last_read_time": read.isoformat() if read else None, "unread": not mine and (read is None or at > read),
        }

    def by_activity(self, chats: list[dict]) -> list[dict]:
        """The chats, the one with the newest message first."""
        place = {message["id"]: place for place, message in enumerate(self.listed)}
        return sorted(chats, key=lambda chat: -place[self.last[chat["jid"]]["id"]])

    def around(self, message: dict, before: int, after: int, tool: str) -> tuple[list[dict], list[dict]]:
        """The messages of its chat before a message, the nearest first, and after it."""
        messages = self.messages[message["id"]][0]["messages"]
        place = next(place for place, other in enumerate(messages) if other is message)
        return first(messages[:place][::-1], sqlite_integer(before, tool)), first(messages[place + 1 :], sqlite_integer(after, tool))

    def one_chat(self, chat: dict | None, tool: str, with_last: bool = True) -> dict:
        if chat is None:
            # What the connector's library says when a tool that promises an object returns none.
            raise ToolError(
                f"Error executing tool {tool}: 1 validation error for DictModel\n  Input should be a valid dictionary [type=dict_type, input_value=None, "
                "input_type=NoneType]\n    For further information visit https://errors.pydantic.dev/2.11/v/dict_type"
            )
        return self.shown_chat(chat, with_last)

    # ------------------------------------------------------------------------------------------------
    # Reading.

    def search_contacts(self, query: str) -> dict:
        found = {}
        chats = [(self.stored_name(chat), chat["jid"]) for chat in self.state["chats"] if chat["jid"].endswith(f"@{PERSON}")]
        for name, jid in sorted(pair for pair in chats if lower(query) in lower(pair[0]) or like(query, pair[1]))[:50]:
            found[jid] = name
        contacts = [(f"{contact['number']}@{PERSON}", contact) for contact in self.state["contacts"]]
        for jid, contact in [pair for pair in contacts if like(query, pair[0]) or any(lower(query) in lower(pair[1].get(kind, "")) for kind in ("name", "push_name", "business_name"))][:50]:
            found.setdefault(jid, self.contact_name(contact["number"]))
        return {"result": [{"phone_number": jid.partition("@")[0], "name": name, "jid": jid} for jid, name in found.items()]}

    def get_contact(self, identifier: str | None, phone_number: str | None, phone: str | None) -> dict:
        identifier = next((given for given in (identifier, phone_number, phone) if given is not None), None)
        if identifier is None:
            raise ToolError("Error executing tool get_contact: Missing required argument: identifier (or phone_number / phone)")
        if not (identifier := identifier.strip()):
            raise ToolError("Error executing tool get_contact: identifier must be non-empty")
        digits = "".join(character for character in identifier if character.isdigit())
        jid = identifier if "@" in identifier or not digits else f"{digits}@{PERSON}"
        hidden, user = jid.endswith("@lid"), jid.partition("@")[0]
        chat = self.chats.get(jid)
        display = (self.display_name(chat) if chat else "") or self.sender_name(jid)
        resolved = display not in (jid, user, *(() if chat else (identifier,)))
        return {
            "identifier": identifier, "jid": jid, "phone_number": None if hidden else user, "lid": user if hidden else None, "name": display if resolved else user,
            "display_name": display, "is_lid": hidden, "resolved": resolved,
        }

    def list_messages(
        self, after: str | None, before: str | None, sender_phone_number: str | None, chat_jid: str | None, query: str | None, limit: int, page: int,
        include_context: bool, context_before: int, context_after: int, sort_by: str,
    ) -> dict:
        limit, page = max(1, min(limit, 500)), max(0, page)

        def bound(text: str, name: str) -> str:
            try:
                return self.stamp(datetime.fromisoformat(text))
            except ValueError as error:
                raise ToolError(f"Error executing tool list_messages: Invalid date format for '{name}': {text}. Please use ISO-8601 format.") from error

        since, until = bound(after, "after") if after else "", bound(before, "before") if before else ""
        self.check_sort(sort_by, "list_messages", "newest", "oldest")
        start = sqlite_integer(page * limit, "list_messages")
        sender = sender_phone_number.partition("@")[0] if sender_phone_number else None
        hits = [
            message for message in self.listed
            if (sender is None or message["from"] == sender) and (not chat_jid or self.messages[message["id"]][0]["jid"] == chat_jid)
            and (not query or lower(query) in lower(self.content(message)))
            and (not since or self.stamp(self.time_of(message)) > since) and (not until or self.stamp(self.time_of(message)) < until)
        ]
        hits = (hits[::-1] if sort_by == "newest" else hits)[start : start + limit]
        if include_context:
            found = {}
            for hit in hits:
                earlier, later = self.around(hit, context_before, context_after, "list_messages")
                found |= {message["id"]: message for message in (*earlier, hit, *later) if message["id"] not in found}
            hits = list(found.values())
        return {"result": [self.shown(message) for message in hits]}

    def check_sort(self, sort_by: str, tool: str, *known: str) -> None:
        if sort_by not in known:
            raise ToolError(f"Error executing tool {tool}: sort_by must be {' or '.join(map(quoted, known))}, not {quoted(sort_by)}")

    def list_chats(self, query: str | None, limit: int, page: int, include_last_message: bool, sort_by: str) -> dict:
        limit, page = max(1, min(limit, 200)), max(0, page)
        self.check_sort(sort_by, "list_chats", "last_active", "name")
        start = sqlite_integer(page * limit, "list_chats")
        chats = [chat for chat in self.state["chats"] if not query or lower(query) in lower(self.display_name(chat)) or like(query, chat["jid"])]
        chats = self.by_activity(chats) if sort_by == "last_active" else sorted(chats, key=self.display_name)
        return {"result": [self.shown_chat(chat, include_last_message) for chat in chats[start : start + limit]]}

    def get_chat(self, chat_jid: str, include_last_message: bool) -> dict:
        return self.one_chat(self.chats.get(chat_jid), "get_chat", include_last_message)

    def get_direct_chat_by_contact(self, sender_phone_number: str) -> dict:
        return self.one_chat(self.chats.get(f"{sender_phone_number.partition('@')[0]}@{PERSON}"), "get_direct_chat_by_contact")

    def get_contact_chats(self, jid: str, limit: int, page: int) -> dict:
        limit, page = max(1, min(limit, 200)), max(0, page)
        start, user = sqlite_integer(page * limit, "get_contact_chats"), jid.partition("@")[0]
        chats = [chat for chat in self.state["chats"] if chat["jid"] == jid or any(message["from"] == user for message in chat["messages"])]
        return {"result": [self.shown_chat(chat) for chat in self.by_activity(chats)[start : start + limit]]}

    def get_last_interaction(self, jid: str) -> dict:
        user = jid.partition("@")[0]
        found = next((message for message in reversed(self.listed) if message["from"] == user or self.messages[message["id"]][0]["jid"] == jid), None)
        return self.shown(found, links=False) if found else {}

    def get_message_context(self, message_id: str, before: int, after: int) -> dict:
        if message_id not in self.messages:
            raise ToolError(f"Error executing tool get_message_context: Message with ID {message_id} not found")
        message = self.messages[message_id][1]
        earlier, later = self.around(message, before, after, "get_message_context")
        return {"message": self.shown(message), "before": [self.shown(other) for other in earlier], "after": [self.shown(other) for other in later]}

    # ------------------------------------------------------------------------------------------------
    # Changing.

    def recipient_problem(self, jid: str) -> str | None:
        """Why WhatsApp takes no message for a jid, None when it does."""
        # Without an @ the library takes the whole text for the server.
        user, _, server = jid.rpartition("@")
        if server == PERSON:
            return None if user in self.people else f"recipient is not on WhatsApp: no LID found for {jid} from server"
        if server == GROUP:
            return None if jid in self.chats else "failed to get group members: that group does not exist"
        if server in ("lid", "newsletter", "broadcast"):
            return f"sending to @{server} is not supported"
        return f"can't send message to unknown server {server}"

    def person(self, jid: str) -> str:
        """The number a jid or a bare number names."""
        return jid.strip().removesuffix(f"@{PERSON}")

    def send_message(self, recipient: str, message: str, quoted_message_id: str, quoted_sender_jid: str, quoted_content: str, mentions: list[str] | None) -> dict:
        def not_sent(why: str) -> dict:
            return unsent(failed(f"Error sending message: {why}"))

        if not recipient:
            return failed("Recipient must be provided")
        if not message:
            return refused("Message or media path is required")
        jid = recipient if "@" in recipient else f"{recipient}@{PERSON}"
        if wrong := self.recipient_problem(jid):
            return not_sent(wrong)
        if quoted_message_id:
            chat, target = self.messages.get(quoted_message_id, (None, None))
            if chat is None or chat["jid"] != jid or is_reaction(target):
                return not_sent(f"quoted message {quoted(quoted_message_id)} not found in chat {quoted(jid)}")
            if not quoted_sender_jid and jid.endswith(f"@{GROUP}"):
                return not_sent("quoted_sender_jid is required for group replies")
            if quoted_sender_jid and self.person(quoted_sender_jid) != target["from"]:
                return not_sent(f"quoted message {quoted(quoted_message_id)} is from {quoted(target['from'])}, not {quoted(quoted_sender_jid)}")
            if quoted_content and quoted_content != self.content(target):
                return not_sent(f"quoted_content is not the text of message {quoted(quoted_message_id)}")
        elif quoted_sender_jid or quoted_content:
            return not_sent("quoted_message_id is required for a quoted reply")
        numbers = list(dict.fromkeys(self.person(mention) for mention in mentions or []))
        if wrong := self.mention_problem(numbers, message):
            return not_sent(wrong)
        # Above those of the messages an earlier run left in the data.
        while (number := self.new_number()) <= self.newest_number:
            pass
        sent = {"id": self.sent_id(number), "number": number, "from": self.state["user"], "text": message}
        sent |= {"reply_to": quoted_message_id} if quoted_message_id else {}
        sent |= {"quoted_content": quoted_content} if quoted_content else {}
        sent |= {"mentions": numbers} if numbers else {}
        if jid not in self.chats:
            self.state["chats"].append({"jid": jid, "messages": [sent]})
        else:
            self.chats[jid]["messages"].append(sent)
        return {"success": True, "message": f"Message sent to {recipient}"}

    def send_reaction(self, recipient: str, message_id: str, emoji: str, from_me: bool, sender_jid: str) -> dict:
        if not recipient:
            return failed("Recipient must be provided")
        if not message_id:
            return failed("Message ID must be provided")
        if not from_me and sender_jid and not re.fullmatch(r"[^@]+@[^@]+", sender_jid):
            return refused("Invalid sender_jid")
        if not from_me and not sender_jid and recipient.endswith(f"@{GROUP}"):
            return refused("sender_jid is required for group reactions when from_me is false")
        if wrong := self.recipient_problem(recipient):
            return unsent({"error": wrong})
        chat, message = self.messages.get(message_id, (None, None))
        if chat is None or chat["jid"] != recipient or is_reaction(message):
            return unsent({"error": f"message {quoted(message_id)} not found in chat {quoted(recipient)}"})
        author, me = message["from"], self.state["user"]
        if from_me != (author == me):
            return unsent({"error": f"message {quoted(message_id)} was {'' if author == me else 'not '}sent by you, but from_me is {str(from_me).lower()}"})
        if sender_jid and self.person(sender_jid) != author:
            return unsent({"error": f"message {quoted(message_id)} is from {quoted(author)}, not {quoted(sender_jid)}"})
        if emoji and not is_emoji(emoji):
            return unsent({"error": f"{quoted(emoji)} is not an emoji"})
        # The person's reaction in the data, which one sent in the run replaces.
        base = next((other["text"] for other in reversed(chat["messages"]) if other.get("reaction_to") == message_id and other["from"] == me), "")
        if not emoji and not message.get("reacted", base):
            return unsent({"error": f"message {quoted(message_id)} has no reaction of yours to remove"})
        if emoji == base:
            message.pop("reacted", None)
        else:
            message["reacted"] = emoji
        return {"success": True, "message": "Reaction sent"}

    def mark_messages_read(self, message_ids: list[str], chat_jid: str, sender_jid: str, timestamp: str | None) -> dict:
        names = [name.strip() for name in message_ids]
        if not names or not all(names):
            return failed("At least one non-empty message ID must be provided")
        if not chat_jid:
            return failed("Chat JID must be provided")
        if chat_jid.endswith(f"@{GROUP}") and not sender_jid:
            return failed("Sender JID must be provided for group read receipts")
        if not re.fullmatch(r"[^@]+@[^@]+", chat_jid):
            return refused("Invalid chat_jid")
        if sender_jid and not re.fullmatch(r"[^@]+(@[^@]+)?", sender_jid.strip()):
            return refused("Invalid sender_jid")
        if timestamp:
            try:
                right = RFC3339.fullmatch(timestamp) and datetime.fromisoformat(timestamp)
            except ValueError:
                right = False
            if not right:
                return refused("timestamp must be RFC 3339")
        expected = (sender_jid or chat_jid).strip().partition("@")[0]
        for name in names:
            chat, message = self.messages.get(name, (None, None))
            if chat is None or chat["jid"] != chat_jid:
                return refused(f"message {quoted(name)} not found in chat {quoted(chat_jid)}")
            if message["from"] == self.state["user"]:
                return refused(f"message {quoted(name)} is outbound; only inbound messages can be marked read")
            if message["from"] != expected:
                return refused(f"message {quoted(name)} sender {quoted(message['from'])} does not match {quoted(expected)}")
        chat = self.chats[chat_jid]
        chat["last_read"] = max(chat.get("last_read", ""), *(self.messages[name][1]["at"] for name in names))
        return {"success": True, "message": "Messages marked as read"}

    def transcribe_audio(self, message_id: str, chat_jid: str, force: bool) -> dict:
        chat, message = self.messages.get(message_id, (None, None))
        if chat is None or chat["jid"] != chat_jid or "media" not in message:
            return failed("Could not obtain the audio file. WhatsApp expires media after a while, so an old voice note may no longer be downloadable.")
        if message["media"] != "audio":
            return failed("This message is not audio. Use download_media instead.")
        if "transcribed" in message and not force:
            return {"success": True, "message": "Transcript already stored", "transcript": self.content(message)}
        if "transcript" not in message:
            return failed("Transcription produced no text")
        message["transcribed"] = True
        return {"success": True, "message": "Transcribed", "transcript": self.content(message)}
