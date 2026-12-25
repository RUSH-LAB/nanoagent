"""Discord: one server, through the connector discord-mcp, signed in as a bot that is a member of the server.

The tools (connector.json, 24 of its 82), what they return and their errors are those of
https://github.com/SaseQ/discord-mcp v1.0.0, commit e134c03 (MIT, see LICENSE), with the server as its default one
(DISCORD_GUILD_ID). connector.json is written from its @Tool and @ToolParam annotations as Spring AI 2.0.0-M4, which it uses,
lists them. Spring AI also gives every answer as a JSON text, in quotes with \\n for a line break, and turns numbers and
booleans into the texts the tools take. JDA 6.4.1 (github.com/discord-jda/JDA), the library it uses, gives the order of
channels and events, the checks made before Discord is asked, and the words of the errors. The connector shows no reactions,
and has no tool to answer a message, only to send one. After the words of an error, what to do instead is ours.

What Discord does follows its documentation (github.com/discord/discord-api-docs at 391bea7, read on 2026-12-25):

  * an id is a snowflake, whose upper bits are the time it was made (reference, Snowflakes);
  * messages are listed newest first, at most 100, before, after or around an id (resources/message, Get Channel Messages);
  * a message has at most 2000 characters; only its author edits it, and others delete it with MANAGE_MESSAGES
    (resources/message, Create, Edit and Delete Message);
  * what the bot may do is what all its roles allow, and ADMINISTRATOR allows everything; writing in a thread has a permission of
    its own; a bot grants and takes only roles below its own highest one (topics/permissions);
  * a channel's name has 1 to 100 characters, its topic at most 1024 (resources/channel);
  * an event's name has 1 to 100 characters, its description at most 1000, its location at most 100. One held elsewhere needs
    a location and an end, one in a voice channel the permission to connect, also to change it. SCHEDULED may become ACTIVE or CANCELED, ACTIVE only
    COMPLETED, and the last two are final (resources/guild-scheduled-event).

What none of these settles, and the choice made here:

  * now is the start of the run's date in UTC; the connector knows no time zone, so the agent sees UTC only;
  * ``before``, ``after`` and ``around`` take any id, also of no message; ``after`` gives those that follow it at once, and ``around`` half
    of ``count`` before it and the rest from it on;
  * a new text channel's name is put in lower case with - for spaces, as Discord's app shows it, and comes last in its category;
  * an emoji is one or a sequence of the characters of Unicode's emoji blocks; a name such as :tada: is unknown, and so are the
    server's own emojis, which the connector cannot add;
  * refused, though Discord would answer it as done: a reaction or a role that is there already, or that is not there to
    remove, and an edit that changes nothing;
  * a bot can write to every person of the server, but not to a bot or one with ``closed_dms``;
  * an event that is over or canceled is no longer listed, and leaves the data; whoever makes one is not counted as interested;
  * ``nsfw``, ``slowmode`` and ``position`` of a new channel are refused by name.

The data file, whose ids are Discord's (17 to 19 digits, as text; the time in one must be before the run) but for messages:

  * ``server``: {id, name, owner}, ``owner`` a member's id, maybe ``boosts``, their number; ``bot``: the id of the member whose account it is;
  * ``roles``, highest first: {id, name, permissions}, ``permissions`` Discord's number (8: administrator), maybe ``color`` (#E91E63),
    ``hoist`` and ``mentionable``. The last is @everyone, whose id is the server's;
  * ``members``, everyone in the server: {id, name, joined, roles}, ``roles`` ids without @everyone, maybe ``global_name``, ``nick``, ``bot``
    and ``closed_dms``;
  * ``channels``, those the bot sees, in the server's order: {id, name, type}, ``type`` CATEGORY, TEXT, NEWS (announcements), FORUM or VOICE; maybe
    ``category``, an id. TEXT and NEWS have ``messages``, and maybe a ``topic``, and ``read_only`` when the bot may not write there;
  * ``threads``, the active ones, also a forum's posts: {id, name, parent, messages}; ``dms``, the bot's private chats: {id, user, messages};
  * ``events``: {id, name, start, creator, interested}, ``interested`` members' ids, with a ``channel`` (VOICE) or a ``location`` and an
    ``end``, maybe ``description``, and ``active`` when it has begun, as it must have if ``start`` is past.

Times are UTC, as 2026-12-21T09:14:05. A message is {id, at, from, text}, its ``id`` a number up to two million no other message has, growing
with time in each chat; the agent sees the id Discord would give it, made of both. Its text is as Discord keeps it (<@id> for a person, <@&id> for a
role, <#id> for a channel). Maybe ``reply_to``, an earlier message's id in the same chat, which is the long id, as a text, once that message is deleted;
and ``reactions``, {emoji: [ids of members]}. What calls add or change has the same form.

The data cannot say: another permission changed for one channel than writing there; that the bot sees no channel; that a role is an integration's, which Discord lets nobody
give; or that a thread is private, so leave private ones out.
"""

import json
import re
import unicodedata
from datetime import UTC, datetime, time, timedelta

from apps import App, ToolError, problem

EPOCH = datetime(2015, 1, 1)  # Discord's
MOST_MESSAGES = 2 * 10**6  # the highest id of a message there may be when the data is loaded, so that new ones have room below 2**22
LONGEST_TEXT, LONGEST_NAME, LONGEST_TOPIC, LONGEST_DESCRIPTION, LONGEST_PLACE = 2000, 100, 1024, 1000, 100
# The permissions used here, by JDA's names, and their bits.
PERMISSIONS = {
    "ADMINISTRATOR": 3, "MANAGE_CHANNEL": 4, "MESSAGE_ADD_REACTION": 6, "MESSAGE_SEND": 11, "MESSAGE_MANAGE": 13, "MESSAGE_HISTORY": 16,
    "VIEW_CHANNEL": 10, "VOICE_CONNECT": 20, "MANAGE_ROLES": 28, "MANAGE_EVENTS": 33, "MESSAGE_SEND_IN_THREADS": 38, "CREATE_SCHEDULED_EVENTS": 44,
}
NO_COLOR = 0x1FFFFFFF
# Where channels of a type are listed in their category; one's own category is before them.
BUCKETS = {"TEXT": 0, "NEWS": 0, "FORUM": 0, "VOICE": 1, "CATEGORY": 2}
PICTURE = "[\U0001f000-\U0001f1e5\U0001f200-\U0001faff\u2600-\u27bf\u2b00-\u2bff\u2300-\u23ff\u2190-\u21ff\u25aa-\u25fe\u2934\u2935\u00a9\u00ae\u203c\u2049\u2122\u2139\u3030\u303d\u3297\u3299]"
EMOJI = re.compile(rf"[\U0001f1e6-\U0001f1ff]{{2}}|[0-9#*]\ufe0f?\u20e3|{PICTURE}[\ufe0f\U0001f3fb-\U0001f3ff]?(?:\u200d{PICTURE}[\ufe0f\U0001f3fb-\U0001f3ff]?)*(?:[\U000e0020-\U000e007f]+)?")

TEXT, FLAG, YES = {"type": "string"}, {"type": "boolean"}, {"type": "boolean", "enum": [True]}
ID = TEXT | {"pattern": "^[1-9][0-9]{16,18}$"}
NUMBER = {"type": "integer", "minimum": 1, "maximum": 2**22 - 1}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


MESSAGES = many(shape(
    {"id": NUMBER, "at": TIME, "from": ID, "text": TEXT}, reply_to={"type": ["integer", "string"]},
    reactions={"type": "object", "additionalProperties": many(ID) | {"minItems": 1}},
))
DATA = shape({
    "server": shape({"id": ID, "name": TEXT, "owner": ID}, boosts={"type": "integer", "minimum": 0}),
    "bot": ID,
    "roles": many(shape({"id": ID, "name": TEXT, "permissions": {"type": "integer", "minimum": 0, "maximum": 2**63 - 1}}, color=TEXT | {"pattern": "^#[0-9A-F]{6}$"}, hoist=FLAG, mentionable=FLAG)),
    "members": many(shape({"id": ID, "name": TEXT, "joined": TIME, "roles": many(ID)}, global_name=TEXT, nick=TEXT, bot=FLAG, closed_dms=FLAG)),
    "channels": many(shape({"id": ID, "name": TEXT, "type": {"enum": list(BUCKETS)}}, category=ID, topic=TEXT, read_only=FLAG, messages=MESSAGES)),
    "threads": many(shape({"id": ID, "name": TEXT, "parent": ID, "messages": MESSAGES})),
    "dms": many(shape({"id": ID, "user": ID, "messages": MESSAGES})),
    "events": many(shape({"id": ID, "name": TEXT, "start": TIME, "creator": ID, "interested": many(ID)}, end=TIME, channel=ID, location=TEXT, description=TEXT, active=YES)),
})


def blank(text: str) -> bool:
    """Whether nothing in the text can be seen."""
    return all(unicodedata.category(character)[0] in "CZ" for character in text)


def snowflake(at: datetime, number: int) -> int:
    return (at - EPOCH) // timedelta(milliseconds=1) << 22 | number


def made(identifier: str) -> datetime:
    """When the thing of this id was made."""
    return EPOCH + timedelta(milliseconds=int(identifier) >> 22)


def shown_id(message: dict) -> str:
    return str(snowflake(datetime.fromisoformat(message["at"]), message["id"]))


def java(at: str) -> str:
    """A time in UTC as Java's OffsetDateTime writes it: without its seconds when they are 0."""
    return at.removesuffix(":00") + "Z"


def plain(emoji: str) -> str:
    """An emoji without the mark that asks for its picture: with and without it, it is one emoji."""
    return emoji.replace("\ufe0f", "")


def refuse(error: str, hint: str = "") -> ToolError:
    return ToolError(f"{error}{'' if error[-1] in '.!?' else '.'} {hint}" if hint else error)


def said(text: str) -> str:
    """An answer as Spring AI gives a text."""
    return json.dumps(text, ensure_ascii=False)


def number(text: str | None, name: str, most: int, otherwise: int) -> int:
    """A count the connector takes as a text."""
    if text is None or blank(text):
        return otherwise
    if not re.fullmatch(r"[+-]?[0-9]{1,10}", text.strip()):
        raise refuse(f"{name} must be an integer between 1 and {most}")
    if not 1 <= int(text) <= most:
        raise refuse(f"{name} must be between 1 and {most}")
    return int(text)


class Discord(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)

        def need(right: object, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        def moment(at: str, where: str) -> datetime:
            try:
                return datetime.fromisoformat(at)
            except ValueError as error:
                raise ValueError(f"{where}: {at}: {error}") from error

        state, self.now = self.state, datetime.combine(self.today, time())
        server = self.server = state["server"]
        self.roles, self.members, self.channels = ({item["id"]: item for item in state[key]} for key in ("roles", "members", "channels"))
        self.threads, self.events = ({item["id"]: item for item in state[key]} for key in ("threads", "events"))
        things = [item for key in ("roles", "members", "channels", "threads", "events", "dms") for item in state[key]]
        need(len({item["id"] for item in things}) == len(things), "two things have the same id")
        need(state["roles"] and state["roles"][-1]["id"] == server["id"] and state["roles"][-1]["name"] == "@everyone", "the last role must be @everyone, with the server's id")
        for item in (server, *things):
            need(made(item["id"]) <= self.now, f"the id {item['id']} is of a time after the start of the run's date")
            need(not blank(item.get("name", "-")) and len(item.get("name", "")) <= LONGEST_NAME, f"{item['id']}: a name has 1 to {LONGEST_NAME} characters")
        need(server["owner"] in self.members and self.members.get(state["bot"], {}).get("bot"), "server.owner and bot are members' ids, and the bot has bot: true")
        need(server["owner"] != state["bot"], "the bot cannot own the server")
        names = [member["name"].casefold() for member in state["members"]]
        need(len(set(names)) == len(names), "two members have the same name")
        for member in state["members"]:
            where = f"the member {member['id']}"
            need(made(server["id"]) <= moment(member["joined"], where) <= self.now, f"{where} joined before the server was made, or after the start of the run's date")
            need(len(set(member["roles"])) == len(member["roles"]) and set(member["roles"]) <= set(self.roles) - {server["id"]}, f"{where}: roles are ids of roles, each once, without @everyone")
            need(not any(blank(member.get(key, "-")) for key in ("nick", "global_name")), f"{where} has an empty nick or global_name")
        need(not state["channels"] or self.allowed("VIEW_CHANNEL"), "the bot needs VIEW_CHANNEL in one of its roles to see the channels")

        numbers: set[int] = set()
        for channel in state["channels"]:
            where, writes = f"the channel {channel['id']}", channel["type"] in ("TEXT", "NEWS")
            need(("messages" in channel) == writes and (writes or not {"topic", "read_only"} & set(channel)), f"{where}: TEXT and NEWS have messages, and only they a topic and read_only")
            need(len(channel.get("topic", "")) <= LONGEST_TOPIC and channel.get("topic") != "", f"{where}: a topic has 1 to {LONGEST_TOPIC} characters")
            parent = self.channels.get(channel["category"], {}) if "category" in channel else None
            need(parent is None or channel["type"] != "CATEGORY" == parent.get("type"), f"{where}: category must be a CATEGORY's id, and a category has none")
            self.check_messages(where, channel, set(self.members), numbers, need, moment)
        for thread in state["threads"]:
            where, parent = f"the thread {thread['id']}", self.channels.get(thread["parent"], {})
            need(parent.get("type") in ("TEXT", "NEWS", "FORUM") and made(parent["id"]) <= made(thread["id"]), f"{where}: parent must be an older TEXT, NEWS or FORUM channel")
            self.check_messages(where, thread, set(self.members), numbers, need, moment)
        need(len({dm["user"] for dm in state["dms"]}) == len(state["dms"]), "a member has two dms")
        for dm in state["dms"]:
            where = f"the dm {dm['id']}"
            need(dm["user"] in self.members and not self.members[dm["user"]].get("bot"), f"{where}: user must be a member, not a bot")
            self.check_messages(where, dm, {dm["user"], state["bot"]}, numbers, need, moment)

        for event in state["events"]:
            where, start = f"the event {event['id']}", moment(event["start"], f"the event {event['id']}")
            need(self.channels.get(event.get("channel"), {}).get("type") == "VOICE" if "channel" in event else "location" in event and "end" in event, f"{where} needs a VOICE channel, or a location and an end")
            need(not ("channel" in event and "location" in event) and not blank(event.get("location", "-")) and len(event.get("location", "")) <= LONGEST_PLACE, f"{where}: a location has 1 to {LONGEST_PLACE} characters, and none is with a channel")
            need("end" not in event or moment(event["end"], where) > max(start, self.now), f"{where} ends before it starts, or is over: leave it out")
            need(event.get("active") or start > self.now, f"{where} started before the run: it is active, or leave it out")
            need(len(event.get("description", "")) <= LONGEST_DESCRIPTION, f"{where}: a description has at most {LONGEST_DESCRIPTION} characters")
            need(event["creator"] in self.members and len(set(event["interested"])) == len(event["interested"]) and set(event["interested"]) <= set(self.members), f"{where}: creator and interested are members' ids, each once")
        # The highest number in use when the data was loaded: new_number() goes on from it, so that no id is used twice.
        if not hasattr(self, "base"):
            self.base = max([0, *numbers, *(int(item["id"]) % 2**22 for item in things if made(item["id"]) == self.now)])
            need(self.base <= MOST_MESSAGES, f"a message's id is at most {MOST_MESSAGES}")

    def check_messages(self, where: str, chat: dict, people: set[str], numbers: set[int], need, moment) -> None:
        last, first, before = 0, made(chat["id"]), []
        for message in chat.get("messages", []):
            here, at = f"{where}, message {message['id']}", moment(message["at"], where)
            need(max(first, last and moment(before[-1]["at"], here) or first) <= at <= self.now and message["id"] > last, f"{here} is not in order of id and time, or is from before the chat was made or after the start of the run's date")
            need(message["id"] not in numbers, f"{here}: another message has this id")
            need(message["from"] in people and not blank(message["text"]) and len(message["text"]) <= LONGEST_TEXT, f"{here} needs from, a member who can write there, and a text of 1 to {LONGEST_TEXT} characters")
            answered = message.get("reply_to")
            if isinstance(answered, str):
                need(re.fullmatch("[1-9][0-9]{16,18}", answered) and int(answered) < int(shown_id(message)) and answered not in map(shown_id, before), f"{here}: reply_to as a text is the long id of an earlier message since deleted")
            else:
                need(answered is None or answered in [earlier["id"] for earlier in before], f"{here}: reply_to is not an earlier message there")
            reactions = message.get("reactions", {"👍": ["-"]})
            need(reactions and len({plain(emoji) for emoji in reactions}) == len(reactions) and all(EMOJI.fullmatch(emoji) for emoji in reactions), f"{here}: reactions are of emojis, each once")
            need(all(len(set(who)) == len(who) and set(who) <= people | {"-"} for who in reactions.values()), f"{here}: a member who can see it reacts once with an emoji")
            numbers.add(message["id"])
            before.append(message)
            last = message["id"]

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The arguments as Spring AI reads them: null as left out, a number and a boolean as a text."""
        return {key: value if not isinstance(value, bool | int | float) else json.dumps(value) for key, value in arguments.items() if value is not None}

    # ------------------------------------------------------------------------------------------------
    # What the tools have in common.

    def new_id(self) -> str:
        return str(snowflake(self.now, self.base + self.new_number()))

    def allowed(self, permission: str) -> bool:
        held = [self.server["id"], *self.members[self.state["bot"]]["roles"]]
        return any(self.roles[role]["permissions"] >> PERMISSIONS[bit] & 1 for role in held for bit in ("ADMINISTRATOR", permission))

    def allow(self, permission: str) -> None:
        if not self.allowed(permission):
            raise refuse(f"Cannot perform action due to a lack of Permission. Missing permission: {permission}", "Nothing was done: only the people who run the server can give it to the bot.")

    def guild(self, asked: str | None) -> dict:
        if asked and asked != self.server["id"]:
            raise refuse("Discord server not found by guildId", "The bot is in one server: leave guildId out.")
        return self.server

    def filled(self, **texts: str | None) -> None:
        for key, text in texts.items():
            if not text:
                raise refuse(f"{key} cannot be null")

    def snowflake_of(self, text: str, name: str = "") -> str:
        """An id as given, if it can be one."""
        if not re.fullmatch("[0-9]{1,20}", text):
            raise refuse(f'{name} is not a valid snowflake value! Provided: "{text[:60]}"' if name else f"The specified ID is not a valid snowflake ({text[:60]}). Expecting a valid long value!", "An id is a long number, such as those the list, read and search tools show.")
        return str(int(text))

    def chat(self, channel_id: str) -> dict:
        """The text or announcement channel, or the thread, of this id."""
        self.filled(channelId=channel_id)
        found = self.snowflake_of(channel_id)
        chat = self.threads.get(found) or self.channels.get(found, {})
        if "messages" not in chat:
            raise refuse("Channel not found by channelId", "list_channels and list_active_threads give the ids. Only TEXT and NEWS channels and threads have messages here.")
        return chat

    def message(self, chat: dict, message_id: str) -> dict:
        self.filled(messageId=message_id)
        self.allow("MESSAGE_HISTORY")
        asked = self.snowflake_of(message_id, "Message ID")
        for message in chat["messages"]:
            if shown_id(message) == asked:
                return message
        raise refuse("10008: Unknown Message", "There is no such message in this channel: read_messages and search_messages give the ids.")

    def member(self, user_id: str, wrong: str) -> dict:
        self.filled(userId=user_id)
        if user_id not in self.members:
            raise refuse(wrong, "search_members gives the ids.")
        return self.members[user_id]

    def link(self, chat: dict, message: dict) -> str:
        return f"https://discord.com/channels/{'@me' if 'user' in chat else self.server['id']}/{chat['id']}/{shown_id(message)}"

    def display(self, chat: dict, text: str) -> str:
        """A text as the connector shows it, with the names of whom and what it mentions."""

        def name(found: re.Match) -> str:
            kind, identifier = found[1], found[2]
            if kind in ("@", "@!") and identifier in self.members:
                return "@" + (self.members[identifier]["name"] if "user" in chat else self.called(self.members[identifier]))
            if kind == "@&" and identifier in self.roles:
                return "@" + self.roles[identifier]["name"]
            if kind == "#" and (channel := self.channels.get(identifier) or self.threads.get(identifier)):
                return "#" + channel["name"]
            return found[0]

        return re.sub("<(@[!&]?|#)([0-9]{17,19})>", name, re.sub("<a?:([A-Za-z0-9_]{2,32}):[0-9]{17,19}>", r":\1:", text))

    def shown(self, chat: dict, message: dict) -> str:
        answered = message.get("reply_to")
        if isinstance(answered, int):
            answered = next(shown_id(one) for one in chat["messages"] if one["id"] == answered)
        reply = f" [Reply to: {answered}]" if answered else ""
        return f"- (ID: {shown_id(message)}) **[{self.members[message['from']]['name']}]** (Author ID: {message['from']}) `{java(message['at'])}`{reply}: ```{self.display(chat, message['text'])}```"

    def history(self, chat: dict, count: str | None, before: str | None, after: str | None, around: str | None) -> str:
        limit = number(count, "count", 100, 100)
        cursors = {key: value for key, value in {"before": before, "after": after, "around": around}.items() if value is not None}
        for key, value in cursors.items():
            if blank(value):
                raise refuse(f"{key} cannot be blank")
        if len(cursors) > 1:
            raise refuse("before, after, and around are mutually exclusive; provide only one")
        if "user" not in chat:
            self.allow("MESSAGE_HISTORY")
        messages = chat["messages"]
        first = max(0, len(messages) - limit)
        for key, value in cursors.items():
            asked = int(self.snowflake_of(value, "Message ID"))
            # Where the id is, or would be, among them.
            place = sum(int(shown_id(message)) < asked + (key == "after") for message in messages)
            first = {"before": max(0, place - limit), "after": place, "around": max(0, place - limit // 2)}[key]
            limit = {"before": place, "after": place + limit, "around": place + limit - limit // 2}[key] - first
        found = messages[first:first + limit][::-1]
        return said(f"**Retrieved {len(found)} messages:** \n" + "\n".join(self.shown(chat, message) for message in found))

    def text(self, text: str, name: str) -> str:
        """The content of a message, if Discord takes it."""
        self.filled(**{name: text})
        if blank(text):
            raise refuse("50006: Cannot send an empty message")
        if len(text) > LONGEST_TEXT:
            raise refuse(f"Content may not be longer than {LONGEST_TEXT} characters!", f"It has {len(text)}. Nothing was sent: shorten it or send it in parts.")
        return text

    def post(self, chat: dict, text: str) -> str:
        message = {"id": self.base + self.new_number(), "at": self.now.isoformat(), "from": self.state["bot"], "text": text}
        chat["messages"].append(message)
        return said(f"Message sent successfully. Message link: {self.link(chat, message)}")

    # ------------------------------------------------------------------------------------------------
    # Messages.

    def read_messages(self, channelId: str, count: str | None = None, before: str | None = None, after: str | None = None, around: str | None = None) -> str:
        return self.history(self.chat(channelId), count, before, after, around)

    def search_messages(self, channelId: str, searchText: str, maxMessages: str | None = None) -> str:
        if blank(searchText):
            raise refuse("searchText cannot be null")
        most = number(maxMessages, "maxMessages", 1000, 500)
        chat = self.chat(channelId)
        self.allow("MESSAGE_HISTORY")
        scanned = chat["messages"][-most:]
        found = [message for message in reversed(scanned) if searchText.lower() in self.display(chat, message["text"]).lower()]
        coverage = f"scanned {len(scanned)} messages, {'the whole history was scanned' if len(scanned) == len(chat['messages']) else 'older messages were not scanned'}"
        if not found:
            return said(f'No messages found containing "{searchText}" ({coverage}).')
        return said(f'**Found {len(found)} messages containing "{searchText}" ({coverage}):**\n' + "\n".join(self.shown(chat, message) for message in found))

    def get_message(self, channelId: str, messageId: str) -> str:
        chat = self.chat(channelId)
        message = self.message(chat, messageId)
        text, answered = f"{self.shown(chat, message)}\n  Jump URL: {self.link(chat, message)}", message.get("reply_to")
        if isinstance(answered, str):
            text += f"\n  Replying to message {answered} (not available, it may have been deleted)"
        elif answered:
            text += "\n  Replying to: " + self.shown(chat, next(one for one in chat["messages"] if one["id"] == answered))
        return said(text)

    def send_message(self, channelId: str, message: str) -> str:
        chat = self.chat(channelId)
        text = self.text(message, "message")
        self.allow("MESSAGE_SEND_IN_THREADS" if "parent" in chat else "MESSAGE_SEND")
        if chat.get("read_only") and not self.allowed("ADMINISTRATOR"):
            raise refuse("Cannot perform action due to a lack of Permission. Missing permission: MESSAGE_SEND", "The bot may read this channel, but not write in it. Nothing was sent.")
        return self.post(chat, text)

    def edit_message(self, channelId: str, messageId: str, newMessage: str) -> str:
        chat = self.chat(channelId)
        message, text = self.message(chat, messageId), self.text(newMessage, "newMessage")
        if message["from"] != self.state["bot"]:
            raise refuse("Attempted to update message that was not sent by this account. You cannot modify other User's messages!")
        if text == message["text"]:
            raise refuse("The message has this content already. Nothing was changed.")
        message["text"] = text
        return said(f"Message edited successfully. Message link: {self.link(chat, message)}")

    def delete_message(self, channelId: str, messageId: str) -> str:
        chat = self.chat(channelId)
        message = self.message(chat, messageId)
        if message["from"] != self.state["bot"]:
            self.allow("MESSAGE_MANAGE")
        for other in chat["messages"]:
            if other.get("reply_to") == message["id"]:
                other["reply_to"] = shown_id(message)
        chat["messages"].remove(message)
        return said("Message deleted successfully")

    def reaction(self, channel_id: str, message_id: str, emoji: str) -> tuple[dict, dict, str]:
        """The chat, the message and, as it is or would be written in its reactions, the emoji."""
        self.filled(emoji=emoji)
        chat = self.chat(channel_id)
        message = self.message(chat, message_id)
        if re.fullmatch(r"(?:\s*[uU]\+[0-9a-fA-F]{1,6})+", emoji):
            points = [int(point, 16) for point in re.findall(r"\+([0-9a-fA-F]+)", emoji)]
            emoji = "".join(chr(point) for point in points if point <= 0x10FFFF)
        if not EMOJI.fullmatch(emoji) or any(unicodedata.category(character) == "Cn" for character in emoji):
            raise refuse("10014: Unknown Emoji", "Give the emoji itself, such as 👍, not its name. The server's own emojis are not supported.")
        return chat, message, next((known for known in message.get("reactions", {}) if plain(known) == plain(emoji)), emoji)

    def add_reaction(self, channelId: str, messageId: str, emoji: str) -> str:
        chat, message, emoji = self.reaction(channelId, messageId, emoji)
        who = message.get("reactions", {}).get(emoji, [])
        if not who:
            self.allow("MESSAGE_ADD_REACTION")
        if self.state["bot"] in who:
            raise refuse(f"The bot has reacted with {emoji} to this message already. Nothing was changed.")
        message.setdefault("reactions", {})[emoji] = [*who, self.state["bot"]]
        return said(f"Added reaction successfully. Message link: {self.link(chat, message)}")

    def remove_reaction(self, channelId: str, messageId: str, emoji: str) -> str:
        chat, message, emoji = self.reaction(channelId, messageId, emoji)
        reactions = message.get("reactions", {})
        if self.state["bot"] not in reactions.get(emoji, []):
            raise refuse(f"The bot has no reaction {emoji} on this message, and this tool removes only its own. Nothing was changed.")
        reactions[emoji].remove(self.state["bot"])
        if not reactions[emoji]:
            del reactions[emoji]
        if not reactions:
            del message["reactions"]
        return said(f"Removed reaction successfully. Message link: {self.link(chat, message)}")

    def dm(self, user_id: str) -> tuple[dict, dict]:
        """A member, and the bot's private chat with them, a new one when there is none yet."""
        member = self.member(user_id, "User not found by userId")
        if user_id == self.state["bot"]:
            raise refuse("You cannot open a PrivateChannel with yourself (SelfUser)")
        return member, next((dm for dm in self.state["dms"] if dm["user"] == user_id), {"user": user_id, "messages": []})

    def read_private_messages(self, userId: str, count: str | None = None, before: str | None = None, after: str | None = None, around: str | None = None) -> str:
        return self.history(self.dm(userId)[1], count, before, after, around)

    def send_private_message(self, userId: str, message: str) -> str:
        member, dm = self.dm(userId)
        text = self.text(message, "message")
        if member.get("bot") or member.get("closed_dms"):
            raise refuse("50007: Cannot send messages to this user", "They do not take private messages from the bot. Nothing was sent.")
        if "id" not in dm:
            dm["id"] = self.new_id()
            self.state["dms"].append(dm)
        return self.post(dm, text)

    # ------------------------------------------------------------------------------------------------
    # The server and its channels.

    def ordered(self) -> list[dict]:
        """The channels as JDA lists them: those of no category first, then each category before its own, text before voice."""
        places = {channel["id"]: place for place, channel in enumerate(self.state["channels"])}

        def key(channel: dict) -> tuple[int, int, int]:
            own = channel["type"] == "CATEGORY"
            return places[channel["id"] if own else channel["category"]] if own or "category" in channel else -1, -1 if own else BUCKETS[channel["type"]], places[channel["id"]]

        return sorted(self.state["channels"], key=key)

    def get_server_info(self, guildId: str | None = None) -> str:
        server, kinds = self.guild(guildId), [channel["type"] for channel in self.state["channels"]]
        boosts = server.get("boosts", 0)
        tier = "NONE" if boosts < 2 else f"TIER_{1 + (boosts >= 7) + (boosts >= 14)}"
        return said(
            f"Server Name: {server['name']}\nServer ID: {server['id']}\nOwner: {self.members[server['owner']]['name']}\nCreated On: {made(server['id']).date()}\nMembers: {len(self.members)}\n"
            f"Channels:  - Text: {kinds.count('TEXT')}\n - Voice: {kinds.count('VOICE')}\n  - Categories: {kinds.count('CATEGORY')}\nBoosts:  - Count: {boosts}\n - Tier: {tier}"
        )

    def list_channels(self, guildId: str | None = None) -> str:
        self.guild(guildId)
        if not self.channels:
            raise refuse("No channels found by guildId")
        return said(f"Retrieved {len(self.channels)} channels:\n" + "\n".join(f"- {channel['type']} channel: {channel['name']} (ID: {channel['id']})" for channel in self.ordered()))

    def get_channel_info(self, channelId: str, guildId: str | None = None) -> str:
        self.guild(guildId)
        self.filled(channelId=channelId)
        found = self.snowflake_of(channelId)
        channel = self.channels.get(found) or self.threads.get(found)
        if channel is None:
            raise refuse("Channel not found by channelId", "list_channels and list_active_threads give the ids.")
        kind = channel.get("type") or ("GUILD_NEWS_THREAD" if self.channels[channel["parent"]]["type"] == "NEWS" else "GUILD_PUBLIC_THREAD")
        lines = [f"Type: {kind}", f"Name: {channel['name']}", f"ID: {found}"]
        if kind == "TEXT":
            lines += [f"Topic: {channel.get('topic', 'none')}", "NSFW: false", "Slowmode: 0s"]
        if kind == "VOICE":
            lines += ["Bitrate: 64000", "User Limit: 0"]
        if kind in ("TEXT", "VOICE", "CATEGORY"):
            lines.append(f"Position: {self.ordered().index(channel)}")
        if kind in ("TEXT", "VOICE") and "category" in channel:
            lines.append(f"Category: {self.channels[channel['category']]['name']} (ID: {channel['category']})")
        if kind == "CATEGORY":
            lines.append(f"Channels: {sum(other.get('category') == found for other in self.state['channels'])}")
        return said("\n".join([*lines, f"Created: {made(found).date()}"]))

    def create_text_channel(
        self, name: str, guildId: str | None = None, categoryId: str | None = None, topic: str | None = None, nsfw: str | None = None, slowmode: str | None = None, position: str | None = None,
    ) -> str:
        self.guild(guildId)
        self.filled(name=name)
        for key, given, usual in (("nsfw", nsfw, "false"), ("slowmode", slowmode, "0"), ("position", position, "")):
            if given and given.lower() != usual:
                raise refuse(f"{key} is not supported here, and nothing was created. Leave it out.")
        self.allow("MANAGE_CHANNEL")
        name = re.sub(r"\s+", "-", name.strip()).lower()
        if blank(name) or len(name) > LONGEST_NAME:
            raise refuse(f"Name must have 1 to {LONGEST_NAME} characters")
        if len(topic or "") > LONGEST_TOPIC:
            raise refuse(f"Topic may not be longer than {LONGEST_TOPIC} characters!", f"It has {len(topic)}.")
        if categoryId and self.channels.get(self.snowflake_of(categoryId), {}).get("type") != "CATEGORY":
            raise refuse("Category not found by categoryId", "list_channels gives the ids of the CATEGORY channels.")
        channel = {"id": self.new_id(), "name": name, "type": "TEXT", "messages": []} | ({"category": str(int(categoryId))} if categoryId else {}) | ({"topic": topic} if topic else {})
        self.state["channels"].append(channel)
        return said(f"Created text channel: {name} (ID: {channel['id']})")

    def list_active_threads(self, guildId: str | None = None) -> str:
        self.guild(guildId)
        if not self.threads:
            return said("No active threads found in the server.")
        lines = [f"- {thread['name']} (ID: {thread['id']}) in #{self.channels[thread['parent']]['name']}" for thread in sorted(self.state["threads"], key=lambda thread: -int(thread["id"]))]
        return said(f"Retrieved {len(lines)} active threads:\n" + "\n".join(lines))

    # ------------------------------------------------------------------------------------------------
    # Members and roles.

    def called(self, member: dict) -> str:
        return member.get("nick") or member.get("global_name") or member["name"]

    def summary(self, member: dict) -> str:
        return (
            f"- User ID: {member['id']} | Username: {member['name']} | Global: {member.get('global_name', 'none')} | Nickname: {member.get('nick', 'none')} | "
            f"Effective: {self.called(member)} | Bot: {str(member.get('bot', False)).lower()}"
        )

    def held(self, member: dict) -> list[dict]:
        """A member's roles, highest first."""
        return [role for role in self.state["roles"] if role["id"] in member["roles"]]

    def search_members(self, query: str, count: str | None = None, guildId: str | None = None) -> str:
        if blank(query):
            raise refuse("query cannot be null")
        self.guild(guildId)
        most, asked = number(count, "count", 100, 25), query.strip()
        found = [self.members[asked]] if asked in self.members else []
        found += [member for member in self.state["members"] if member not in found and any(asked.lower() in member.get(key, "").lower() for key in ("name", "global_name", "nick"))]
        if not found:
            return said(f"No members found for query {asked}")
        return said(f"**Found {len(found[:most])} member candidate(s):**\n" + "\n".join(map(self.summary, found[:most])))

    def get_member_by_id(self, userId: str, guildId: str | None = None) -> str:
        self.guild(guildId)
        member = self.member(userId, f"No guild member found with userId {userId[:60]}.")
        roles = ", ".join(f"{role['name']} (ID: {role['id']})" for role in self.held(member)) or "none"
        return said(f"**Member found:**\n{self.summary(member)} | Joined: {java(member['joined'])} | Roles: {roles}")

    def list_roles(self, guildId: str | None = None) -> str:
        self.guild(guildId)
        lines = [
            f"- **{role['name']}** (ID: {role['id']})\n  • Color: {role.get('color', 'None')} (RGB: {int(role['color'][1:], 16) if 'color' in role else NO_COLOR})\n  • Position: {place}\n"
            f"  • Hoisted: {str(role.get('hoist', False)).lower()}\n  • Mentionable: {str(role.get('mentionable', False)).lower()}\n  • Permissions: {role['permissions']}"
            for place, role in zip(range(len(self.roles) - 2, -2, -1), self.state["roles"], strict=True)
        ]
        return said(f"Retrieved {len(lines)} roles:\n" + "\n".join(lines))

    def grant(self, guild_id: str | None, user_id: str, role_id: str, verb: str) -> tuple[dict, dict]:
        """The member and the role, when the bot may give (``verb`` assign) or take (remove) it."""
        self.guild(guild_id)
        self.filled(userId=user_id, roleId=role_id)
        member = self.member(user_id, "User not found in this server by userId")
        role = self.roles.get(self.snowflake_of(role_id))
        if role is None:
            raise refuse("Role not found by roleId", "list_roles gives the ids.")
        if role["id"] == self.server["id"]:
            raise refuse(f"Cannot {verb} the @everyone role - all members have it by default")
        if not self.allowed("MANAGE_ROLES"):
            raise refuse("Bot lacks permission to manage roles on this server")
        ranks = [one["id"] for one in self.state["roles"]]
        if ranks.index(role["id"]) <= min(map(ranks.index, self.members[self.state["bot"]]["roles"]), default=len(ranks) - 1):
            raise refuse(f"Cannot {verb} this role - it is higher in the hierarchy than the bot's highest role")
        return member, role

    def assign_role(self, userId: str, roleId: str, guildId: str | None = None) -> str:
        member, role = self.grant(guildId, userId, roleId, "assign")
        if role["id"] in member["roles"]:
            raise refuse(f"{member['name']} has the role {role['name']} already. Nothing was changed.")
        member["roles"].append(role["id"])
        return said(f"Successfully assigned role **{role['name']}** to user **{member['name']}** (ID: {member['id']})")

    def remove_role(self, userId: str, roleId: str, guildId: str | None = None) -> str:
        member, role = self.grant(guildId, userId, roleId, "remove")
        if role["id"] not in member["roles"]:
            raise refuse(f"{member['name']} does not have the role {role['name']}. Nothing was changed.")
        member["roles"].remove(role["id"])
        if not self.allowed("VIEW_CHANNEL"):
            raise refuse("Without this role the bot would see no channel any more, which is not supported here. Nothing was changed.")
        return said(f"Successfully removed role **{role['name']}** from user **{member['name']}** (ID: {member['id']})")

    # ------------------------------------------------------------------------------------------------
    # Events.

    def event(self, event_id: str) -> dict:
        self.filled(eventId=event_id)
        found = self.events.get(self.snowflake_of(event_id))
        if found is None:
            raise refuse("Scheduled event not found by eventId", "list_guild_scheduled_events gives the ids.")
        return found

    def moment(self, text: str) -> str:
        """A time as the data has it, from one with its offset from UTC."""
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\.[0-9]{1,9})?)?(Z|[+-][0-9]{2}:[0-9]{2})", text):
                raise ValueError
            at = datetime.fromisoformat(text).astimezone(UTC).replace(tzinfo=None, microsecond=0)
        except (ValueError, OverflowError):
            raise refuse(f"Invalid ISO8601 timestamp: {text[:60]}.", "It needs the offset from UTC, as in 2027-01-08T19:00:00-06:00 or 2027-01-09T01:00:00Z.") from None
        if at <= self.now:
            raise refuse("Cannot schedule event in the past!", f"It is {java(self.now.isoformat())} now.")
        if at >= self.now.replace(year=self.now.year + 5, day=28 if (self.now.month, self.now.day) == (2, 29) else self.now.day):
            raise refuse("Scheduled start and end times must be within five years.")
        return at.isoformat()

    def details(self, name: str | None, description: str | None, location: str | None) -> dict:
        """What of an event is given as text, if Discord takes it."""
        given = {}
        for key, text, most in (("name", name, LONGEST_NAME), ("description", description, LONGEST_DESCRIPTION), ("location", location, LONGEST_PLACE)):
            if text:
                if key != "description" and blank(text):
                    raise refuse(f"{key.title()} may not be blank")
                if len(text) > most:
                    raise refuse(f"{key.title()} may not be longer than {most} characters!", f"It has {len(text)}.")
                given[key] = text
        return given

    def when(self, event: dict, joined: str) -> str:
        return f"  • Start: {java(event['start'])}" + (f"{joined}End: {java(event['end'])}" if "end" in event else "")

    def kind(self, event: dict) -> str:
        return "VOICE" if "channel" in event else "EXTERNAL"

    def create_guild_scheduled_event(
        self, name: str, scheduledStartTime: str, entityType: str, guildId: str | None = None, description: str | None = None, scheduledEndTime: str | None = None, channelId: str | None = None,
        location: str | None = None,
    ) -> str:
        self.guild(guildId)
        self.filled(name=name, entityType=entityType)
        if entityType not in ("1", "2", "3"):
            raise refuse("entityType must be 1 (Stage), 2 (Voice), or 3 (External)")
        event = {"id": "", "name": "", "start": self.moment(scheduledStartTime), "creator": self.state["bot"], "interested": []}
        if entityType == "3":
            self.filled_for("External", location=location, scheduledEndTime=scheduledEndTime)
            self.allow("CREATE_SCHEDULED_EVENTS")
        else:
            self.filled_for("Stage and Voice", channelId=channelId)
            channel = self.channels.get(self.snowflake_of(channelId))
            if channel is None:
                raise refuse("Channel not found by channelId", "list_channels gives the ids of the VOICE channels.")
            self.allow("CREATE_SCHEDULED_EVENTS")
            if channel["type"] != "VOICE":
                raise refuse("Invalid parameter: Can only set location to Voice and Stage Channels!", "For anywhere else use entityType 3 with a location and an end.")
            self.allow("VOICE_CONNECT")
            event["channel"], location = channel["id"], None
        event |= self.details(name, description, location)
        if scheduledEndTime:
            event["end"] = self.moment(scheduledEndTime)
            if event["end"] <= event["start"]:
                raise refuse("Cannot schedule event to end before its starting!")
        event["id"] = self.new_id()
        self.state["events"].append(event)
        lines = [f"**{event['name']}** (ID: {event['id']})", f"  • Type: {self.kind(event)}", "  • Status: SCHEDULED", self.when(event, "\n  • ")]
        if "channel" in event:
            lines.append(f"  • Channel: {channel['name']} (ID: {channel['id']})")
        lines += [f"  • {key.title()}: {event[key]}" for key in ("location", "description") if key in event]
        return said("\n".join(["Created scheduled event:", *lines, "  • Interested: 0 users"]))

    def filled_for(self, events: str, **texts: str | None) -> None:
        for key, text in texts.items():
            if not text:
                raise refuse(f"{key} is required for {events} events")

    def edit_guild_scheduled_event(
        self, eventId: str, guildId: str | None = None, status: str | None = None, name: str | None = None, description: str | None = None, scheduledStartTime: str | None = None, location: str | None = None,
    ) -> str:
        self.guild(guildId)
        event = self.event(eventId)
        if not (event["creator"] == self.state["bot"] and self.allowed("CREATE_SCHEDULED_EVENTS")):
            self.allow("MANAGE_EVENTS")
        if "channel" in event:
            self.allow("VOICE_CONNECT")
        changes = self.details(name, description, location)
        if scheduledStartTime:
            changes["start"] = self.moment(scheduledStartTime)
        active, dropped = event.get("active"), set()
        if status:
            if status not in ("1", "2", "3", "4"):
                raise refuse("status must be 1 (Scheduled), 2 (Active), 3 (Completed), or 4 (Canceled)")
            if status == "1":
                raise refuse("Cannot change scheduled event status to SCHEDULED")
            if (status == "3") != bool(active):
                raise refuse(f"Cannot perform status update! A scheduled event with status {'ACTIVE can only be set to COMPLETED' if active else 'SCHEDULED can only be set to ACTIVE or CANCELED'} status.")
            if status == "2":
                changes["active"] = True
        if active and {"start", "location"} & set(changes):
            raise refuse("Cannot update start time or location of non-scheduled event!", "It has begun.")
        if "location" in changes and "channel" in event:
            if "end" not in event:
                raise refuse("Missing required parameter: End Time", "This event is in a voice channel and has no end, which one elsewhere needs.")
            dropped = {"channel"}
        if "end" in event and changes.get("start", "") >= event["end"]:
            raise refuse("Cannot schedule event to end before starting!", f"It ends at {java(event['end'])}, which this tool cannot change.")
        if status in ("3", "4"):
            self.state["events"].remove(event)
        elif all(event.get(key) == value for key, value in changes.items()):
            raise refuse("Nothing to change: give a new status, name, description, scheduledStartTime or location.")
        for key in dropped:
            del event[key]
        event |= changes
        return said(f"Successfully updated scheduled event: {event['name']} (ID: {event['id']})")

    def list_guild_scheduled_events(self, guildId: str | None = None, withUserCount: str | None = None) -> str:
        self.guild(guildId)
        if not self.events:
            return said("No scheduled events found on this server.")
        lines = []
        for event in sorted(self.state["events"], key=lambda event: (event["start"], int(event["id"]))):
            lines += [f"- **{event['name']}** (ID: {event['id']})", f"  • Type: {self.kind(event)} | Status: {'ACTIVE' if event.get('active') else 'SCHEDULED'}", self.when(event, " | ")]
            if not withUserCount or withUserCount.lower() == "true":
                lines.append(f"  • Interested: {len(event['interested'])} users")
        return said(f"Retrieved {len(self.events)} scheduled events:\n" + "\n".join(lines))

    def get_guild_scheduled_event_users(self, eventId: str, guildId: str | None = None, limit: str | None = None, withMember: str | None = None) -> str:
        self.guild(guildId)
        event = self.event(eventId)
        members = [self.members[one] for one in event["interested"]][:number(limit, "limit", 100, 100)]
        if not members:
            return said(f"No interested users found for event: {event['name']}")
        lines = []
        for member in members:
            lines.append(f"- **{member['name']}** (ID: {member['id']})")
            if not withMember or withMember.lower() == "true":
                lines += [f"  • Roles: {', '.join(f'{role["name"]} ({role["id"]})' for role in self.held(member))}"] if member["roles"] else []
                lines += [f"  • Nickname: {member['nick']}"] if "nick" in member else []
        return said(f"Retrieved {len(members)} interested users for event **{event['name']}**:\n" + "\n".join(lines))
