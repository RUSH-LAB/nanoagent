"""Telegram, a person's own account, through the connector telegram-mcp.

The tools (connector.json, 25 of its 181) with their schemas, what they return and their errors are those of
https://github.com/chigwell/telegram-mcp at v3.5.62, commit 9b95926 (telegram_mcp/tools/, runtime.py; Apache-2.0, see
LICENSE), with one account, "default", and no chat limits set. connector.json is what the library it locks (mcp 1.30.0)
lists for their signatures and docstrings. As there, a failure is an ordinary answer, but for get_participants, all times
are UTC, a date filter is a day in UTC, a text or name is read without the spaces around it and its control and invisible
characters (sanitize.py; the state keeps it as it was sent), a sent message is in plain text, and list_messages with ``from_date`` and no
search gives the oldest first. Telegram's own errors keep the connector's words, and get a hint of ours on what to do.

What Telegram does follows its pages, read on 2026-12-25 (core.telegram.org unless another is named):

  * private chats and basic groups number their messages together, each supergroup and channel its own (api/channel); a
    basic group has at most 200 members (api/channel), a title 1 to 128 characters (bots/api, setChatTitle);
  * a text has 1 to 4096 characters, a caption at most 1024 (bots/api, sendMessage; api/config);
  * anyone may delete any message of a private chat, for both sides, and only their own in a group
    (telegram.org/faq), where an admin may delete all; a deleted message leaves no mark;
  * a group may keep its members from sending, pinning and inviting; its admins still may (constructor/chatBannedRights);
  * a channel's admins may edit its posts however old (telegram.org/tour/channels). The limit on the age of what is edited also
    does not hold in Saved Messages, nor in a supergroup for whoever may pin there, and a forwarded message is never
    edited (github.com/telegramdesktop/tdesktop at ee5819b: canEditMessagesIndefinitely, canBeEdited);
  * a chat can have several pinned messages (api/pin); a protected chat's messages cannot be forwarded, and a channel does
    not tell who reacted (the errors of method/messages.forwardMessages and messages.getMessageReactionsList);
  * without Premium a person has one reaction on a message, of REACTIONS (api/config; bots/api, ReactionTypeEmoji);
  * a number shows once one has it, and adding someone by username does not show theirs (telegram.org/faq;
    api/contacts); people can be found by username without being contacts (telegram.org/faq; method/contacts.search).

What no page or code settles, and the choice made here:

  * now is the start of the run's date in UTC, the time of all that is sent, edited or created in the run;
  * a search finds messages with every word of the query, in any order, by a word's beginning or as apps.hits compares
    words, "in quotes" word for word, in the text or a document's name, newest first. Telegram documents no more than "a
    text query". Contacts and people with a chat are found by name so, by a part of their username or their number, and
    before others, who are found by a part of the username only;
  * the limit on editing is 48 hours: Telegram says there is one (constructor/config, edit_time_limit) and gives 48 hours
    for bots; a medium without a caption cannot be edited;
  * edit_message keeps ** and the like as typed, though the connector reads Markdown there;
  * a channel's admin may post, edit, delete, pin and invite; no one else may, or sees its members and admins;
  * refused, though the connector would answer them as done: an unknown message, chat or person, also as one of
    several to forward; pinning what is pinned and unpinning what is not; the reaction that is there already; a limit
    below 1; an unknown chat_type; an empty query;
  * a chat is named by its id, with or without its -100, @username, t.me link, or whole title when only one has it; a person by
    id, @username or number. The connector would tell the agent to ask the person about any other name and to save it with a
    tool left out here; this app says which tools give ids. Answers name a chat by its id, however it was asked for;
  * parse_mode, format_date, custom_emojis, topic_id, send_as, schedule_date, drop_media_captions and custom reactions are
    refused by name, as is a second reaction;
  * a reply to a deleted message no longer says what it answered; pins and new members leave no service message; sending
    does not mark a chat read; a message has no ``links`` or ``formatting``, and get_chat says nothing of a photo;
  * list_chats has pinned chats first, then by the last message; when a reaction was made is not told (null);
  * someone whose privacy refuses invitations (``refuses_invites``) is "not added" by create_group and invite_to_group. Telegram
    answers so and may tell more (api/invites), but the connector passes on the id alone. invite_to_group thus never says
    why, and agents try again: no case should turn on it.

The data file: ``user``, the person: {id, first_name}, maybe ``last_name``, ``username`` and ``phone``; ``users``, everyone else on
Telegram the case needs, with the same fields, ``phone`` only when the person can see it, and maybe ``contact`` (true),
``bot``, ``verified``, ``about``, ``hidden_phone`` (instead of ``phone``: their number, by which add_contact finds them) and ``refuses_invites``; and ``chats``:

  * a private chat {id, messages}, its id the other person's, or the user's own for Saved Messages;
  * a group {id, type, title, members, admins, messages}, ``type`` group, with an id such as -4021, or supergroup, with one such as
    -1001234567890; maybe ``username``, ``about``, ``created_at``, ``protected``, and ``members_cannot``, a list of send, pin and invite;
  * a channel, the same with ``type`` channel, whose ``members`` are given when the user is an admin, and otherwise their
    number, ``member_count``.

Any chat may be ``muted``, ``archived`` or ``pinned``, and have ``read_to``, the id of the last message that was read (0: none);
without it all are read. Messages are in order of id and time: {id, at, from, text}, ``at`` in UTC as 2026-12-21T09:14:05,
``from`` a person's id, or in a channel its own; maybe ``reply_to``, an earlier message's id; ``media``, as the connector shows it
(photo, document: lease.pdf), the text being its caption; ``edited``, a time; ``pinned``; ``views`` in a channel, and ``by``, the
person who posted there: without it a post counts as another's, not sent by the user; ``reactions``,
{emoji: [ids of people]}; and ``forwarded``, {at, from} of the original, with its ``post`` id if ``from`` is a channel, or a ``name``
for ``from`` when its author is hidden. What is sent, created and added in the run has the same form.

The connector knows no time zone, so the agent sees UTC only. When a case asks about days ("yesterday", "on Friday"), its
messages must be further from midnight UTC than the user's UTC offset, so that each is on the same day for both.
"""

import json
import re
import unicodedata
import zlib
from datetime import datetime, time, timedelta
from typing import Any

from apps import App, ToolError, hits, problem, terms

LONGEST_TEXT, LONGEST_CAPTION, LONGEST_TITLE, MOST_IN_GROUP = 4096, 1024, 128, 200
EDITABLE = timedelta(hours=48)
CHANNEL_IDS = -(10**12)  # a supergroup's or channel's id is this less its number
HIGHEST_MESSAGE, HIGHEST_GROUP = 10**9, 10**11  # but for what is made in a run, so that it has room
REACTIONS = set(
    "❤ 👍 👎 🔥 🥰 👏 😁 🤔 🤯 😱 🤬 😢 🎉 🤩 🤮 💩 🙏 👌 🕊 🤡 🥱 🥴 😍 🐳 ❤‍🔥 🌚 🌭 💯 🤣 ⚡ 🍌 🏆 💔 🤨 😐 🍓 🍾 💋 🖕 😈 😴 😭 🤓 👻 👨‍💻 👀 🎃 🙈 😇 😨 🤝 ✍ 🤗 🫡 🎅 🎄 ☃ 💅 🤪 🗿 🆒 💘 🙉 🦄 😘 💊 🙊 😎 👾 🤷‍♂ 🤷 🤷‍♀ 😡".split()
)
NO_CAPTION = ("sticker", "video_note", "contact", "geo")
UNSUPPORTED = dict.fromkeys(("parse_mode", "format_date", "custom_emojis"), "a text is plain") | {
    "topic_id": "no chat has topics", "send_as": "all is sent as this account", "schedule_date": "no message can be sent later",
    "drop_media_captions": "a caption is always forwarded",
}
KINDS = {"group": "Group (Basic)", "supergroup": "Supergroup", "channel": "Channel"}

TEXT, FLAG, YES = {"type": "string"}, {"type": "boolean"}, {"type": "boolean", "enum": [True]}
ID, PEER = {"type": "integer", "minimum": 1}, {"type": "integer", "minimum": -2 * 10**12, "maximum": 10**12 - 1}
PERSON = PEER | {"minimum": 1}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}
USERNAME, PHONE = TEXT | {"pattern": "^[A-Za-z][A-Za-z0-9_]{3,31}$"}, TEXT | {"pattern": "^[1-9][0-9]{6,14}$"}
MEDIA = TEXT | {"pattern": "^(photo|voice|video_note|gif|video|audio|contact|geo|sticker( [^ ]+)?|document(: .*[^ ])?)$"}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


MESSAGE = shape(
    {"id": ID, "at": TIME, "from": PEER, "text": TEXT}, reply_to=ID, media=MEDIA, edited=TIME, pinned=YES, views=ID | {"minimum": 0}, by=PERSON,
    reactions={"type": "object", "additionalProperties": many(PERSON) | {"minItems": 1}}, forwarded=shape({"at": TIME}, **{"from": PEER}, name=TEXT, post=ID),
)
CHAT = shape(
    {"id": PEER, "messages": many(MESSAGE)}, type={"enum": list(KINDS)}, title=TEXT, username=USERNAME, about=TEXT, created_at=TIME, members=many(PERSON),
    member_count=ID, admins=many(PERSON), members_cannot=many({"enum": ["send", "pin", "invite"]}), protected=FLAG, muted=FLAG, archived=FLAG, pinned=FLAG,
    read_to=ID | {"minimum": 0},
)
NAMED = {"id": PERSON, "first_name": TEXT}
PRIVATE_FIELDS = {"id", "messages", "muted", "archived", "pinned", "read_to"}
USER = shape(NAMED, last_name=TEXT, username=USERNAME, phone=PHONE)
OTHER = shape(NAMED, last_name=TEXT, username=USERNAME, phone=PHONE, hidden_phone=PHONE, about=TEXT, contact=FLAG, bot=FLAG, verified=FLAG, refuses_invites=FLAG)
DATA = shape({"user": USER, "users": many(OTHER), "chats": many(CHAT)})


def blank(text: str) -> bool:
    """Whether nothing in the text can be seen."""
    return all(unicodedata.category(character)[0] in "CZ" for character in text)


def cleaned(text: str, longest: int = 16384) -> str:
    """A text as the connector's sanitize_user_content gives it to the agent."""

    def joins(place: int) -> bool:
        """Whether the joiner there is part of an emoji, or of a word in a script that needs it."""
        around = text[max(0, place - 1) : place] + text[place + 1 : place + 2]
        if text[place] not in "\u200c\u200d" or len(around) < 2:
            return False
        emoji = all(unicodedata.category(one) == "So" or one == "\ufe0f" or "\U0001f3fb" <= one <= "\U0001f3ff" for one in around)
        letters = all(re.match("[\u0600-\u08ff\u0900-\u0dff\ufb50-\ufdff\ufe70-\ufeff]", one) and unicodedata.category(one)[0] in "LM" for one in around)
        return letters or emoji and text[place] == "\u200d"

    kept = "".join(one for place, one in enumerate(text) if one in "\n\t" or unicodedata.category(one) not in ("Cc", "Cf", "Zl", "Zp") or joins(place))
    kept = re.sub(r"\n{3,}", "\n\n", kept).strip() or "[empty]"
    return kept if len(kept) <= longest else f"{kept[:longest]}... [truncated]"


def cleaned_name(text: str) -> str:
    """A name or title as its sanitize_name gives it: on one line."""
    return re.sub(" {2,}", " ", re.sub(r"[\n\t]", " ", cleaned(text, 256))).strip()


def fits(query: str, *texts: str) -> bool:
    """Whether the texts have every term of the query, or, when it has no word, such as an emoji, the query itself."""
    asked = terms(query)
    return hits(query, *texts, start=True) == len(asked) if asked else any(query.strip() in text for text in texts)


def name(peer: dict) -> str:
    return cleaned_name(peer["title"] if "title" in peer else " ".join(peer[part] for part in ("first_name", "last_name") if part in peer))


def media_shown(message: dict) -> dict:
    kind, colon, file = message.get("media", "").partition(": ")
    return {"media": kind + colon + (cleaned_name(file).replace("|", "\\|") if file else "")} if kind else {}


def digits(phone: str) -> str:
    return re.sub(r"[ ().+-]", "", phone)


def utc(at: str) -> str:
    return f"{at}+00:00"


def results(records: list[dict], **more: Any) -> str:
    return json.dumps({"results": records} | more, ensure_ascii=False)


class Telegram(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)

        def need(right: Any, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        def moment(at: str, where: str) -> str:
            try:
                datetime.fromisoformat(at)
            except ValueError as error:
                raise ValueError(f"{where}: {at}: {error}") from error
            need("2013-08-14" <= at <= self.now, f"{where}: {at} is before Telegram or after the start of the run's date")
            return at

        self.now = datetime.combine(self.today, time()).isoformat()
        self.me = self.state["user"]["id"]
        everyone = [self.state["user"], *self.state["users"]]
        self.people = {person["id"]: person for person in everyone}
        need(len(self.people) == len(everyone), "two people have the same id")
        for person in everyone:
            need(not blank(person["first_name"]) and not blank(person.get("last_name", "-")), f"the person {person['id']} has an empty name")
        need(not any("phone" in person and "hidden_phone" in person for person in everyone), "a person has phone or hidden_phone, not both")
        phones = [person[field] for person in everyone for field in ("phone", "hidden_phone") if field in person]
        need(len(set(phones)) == len(phones), "two people have the same phone")

        chats = self.state["chats"]
        self.chats = {chat["id"]: chat for chat in chats}
        need(len(self.chats) == len(chats), "two chats have the same id")
        usernames = [peer["username"].casefold() for peer in (*everyone, *chats) if "username" in peer]
        need(len(set(usernames)) == len(usernames), "two people or chats have the same username")
        box = []
        for chat in chats:
            self.check_chat(chat, need, moment)
            if not self.own_numbers(chat["id"]):
                box += [(message["id"], message["at"]) for message in chat["messages"]]
        box.sort()
        for (one, at), (other, later) in zip(box, box[1:], strict=False):
            need(one != other and at <= later, f"messages {one} and {other}: private chats and basic groups number their messages together, in order of time")
        # The highest ids there were when the data was loaded: new_number() goes on from them, so that no id is used twice.
        if not hasattr(self, "base"):
            self.base = {chat["id"]: chat["messages"][-1]["id"] if chat["messages"] else 0 for chat in chats if self.own_numbers(chat["id"])}
            self.base["box"] = box[-1][0] if box else 0
            self.base["group"] = max((-chat["id"] for chat in chats if chat.get("type") == "group"), default=0)

    def check_chat(self, chat: dict, need: Any, moment: Any) -> None:
        chat_id, kind, members, admins = chat["id"], chat.get("type"), chat.get("members", []), chat.get("admins", [])
        where = f"chat {chat_id}"
        if kind is None:
            need(chat_id in self.people, f"{where} is neither a person in the data nor a group or channel with a type")
            need(set(chat) <= PRIVATE_FIELDS, f"{where} is a private chat, which has no {', '.join(set(chat) - PRIVATE_FIELDS)}")
        else:
            need(CHANNEL_IDS < chat_id < 0 if kind == "group" else chat_id < CHANNEL_IDS, f"{where}: not an id of a {kind}, such as {-4021 if kind == 'group' else -1001234567890}")
            need(kind != "group" or chat_id >= -HIGHEST_GROUP or chat.get("created_at") == self.now, f"{where}: a basic group's id is at least -{HIGHEST_GROUP}")
            need(not blank(chat.get("title", "")) and len(chat["title"]) <= LONGEST_TITLE, f"{where} needs a title of 1 to {LONGEST_TITLE} characters")
            need(kind != "group" or "username" not in chat and len(members) <= MOST_IN_GROUP, f"{where}: a basic group has no username and at most {MOST_IN_GROUP} members")
            need("admins" in chat and len(set(admins)) == len(admins) and set(admins) <= set(self.people), f"{where} needs admins, each a person in the data, and once")
            listed = kind != "channel" or self.me in admins
            need(("members" in chat) == listed and ("member_count" in chat) != listed, f"{where} needs {'members' if listed else 'member_count'}, and only that")
            need(not listed or len(set(members)) == len(members) and {self.me, *admins} <= set(members) <= set(self.people), f"{where}: its members are people in the data, each once, the user and the admins among them")
            need(kind != "channel" or all(member in admins or not self.people[member].get("bot") for member in members), f"{where}: a bot can only be an admin of a channel")
            cannot = chat.get("members_cannot", [])
            need("members_cannot" not in chat or kind != "channel" and len(set(cannot)) == len(cannot), f"{where}: members_cannot is for groups, and names each once")
            moment(chat.get("created_at", self.now), where)
        ids, before = {}, chat.get("created_at", "")
        for message in chat["messages"]:
            here, author, text, media = f"{where}, message {message['id']}", message["from"], message["text"], message.get("media")
            need(message["id"] > max(ids, default=0) and before <= moment(message["at"], here), f"{here} is not in order of id and time")
            need(author == chat_id if kind == "channel" else author in (self.people if kind else (self.me, chat_id)), f"{here}: {author} cannot have written in this chat")
            need(message["id"] <= HIGHEST_MESSAGE or message["at"] == self.now, f"{here}: a message's id is at most {HIGHEST_MESSAGE}")
            need(not blank(text) or media and not text, f"{here} is empty")
            need(len(text) <= (LONGEST_CAPTION if media else LONGEST_TEXT) and not (text and media and media.startswith(NO_CAPTION)), f"{here}: its text is too long, or {media} has no caption")
            need(message.get("reply_to", 0) in {0, *ids}, f"{here}: reply_to is not an earlier message of the chat")
            need(message["at"] <= moment(message.get("edited", self.now), here), f"{here} was edited before it was sent")
            need(kind == "channel" or not {"views", "by"} & set(message), f"{here}: only a channel's messages have views and by")
            need(message.get("by", self.me) in self.people, f"{here}: by is not a person in the data")
            reactions = message.get("reactions", {})
            who = [person for people in reactions.values() for person in people]
            need("reactions" not in message or reactions and set(reactions) <= REACTIONS, f"{here}: reactions are of {' '.join(sorted(REACTIONS))}, written so")
            need(len(set(who)) == len(who) and set(who) <= (set(self.people) if kind else {self.me, chat_id}), f"{here}: a person reacts once, and is in the data")
            if origin := message.get("forwarded"):
                source = origin.get("from")
                public = self.chats.get(source, {}).get("type") == "channel"
                need(("from" in origin) != ("name" in origin) and not blank(origin.get("name", "-")), f"{here}: forwarded needs from or name")
                need(source is None or source in self.people or public, f"{here}: forwarded from {source}, who is neither a person nor a channel in the data")
                need(public or "post" not in origin, f"{here}: only a channel's message has a post id")
                need(moment(origin["at"], here) <= message["at"], f"{here} was forwarded before the original was sent")
            ids[message["id"]], before = message, message["at"]
        need(chat.get("read_to", 0) in {0, *ids}, f"{where}: read_to is not a message of the chat, or 0")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The arguments as the connector's library reads them: a number, a boolean and a list may be written as a text,
        5 as 5.0. Refuses what no tool here supports, and keeps the tool's name for the errors."""
        self.tool = tool["name"]

        def read(schema: dict[str, Any], value: Any) -> Any:
            options = [schema, *schema.get("anyOf", [])]
            types = {option.get("type") for option in options}
            if isinstance(value, str) and "array" in types:
                try:
                    parsed = json.loads(value)
                except (ValueError, RecursionError):
                    parsed = None
                value = parsed if isinstance(parsed, list) else value
            if isinstance(value, list):
                items = next((option["items"] for option in options if "items" in option), {})
                return [read(items, item) for item in value]
            if isinstance(value, float) and value.is_integer() and "integer" in types:
                return int(value)
            if isinstance(value, str) and "string" not in types:
                if "integer" in types and re.fullmatch(r"[+-]?[0-9]{1,19}", value.strip()):
                    return int(value)
                if "boolean" in types and value.lower() in ("true", "false"):
                    return value.lower() == "true"
            return value

        known = tool["inputSchema"].get("properties", {})
        given = {key: read(known.get(key, {}), value) for key, value in arguments.items()}
        for key, why in UNSUPPORTED.items():
            if key in known and given.get(key):
                raise self.failed(f"{key} is not supported here: {why}. Nothing was done.")
        account = given.get("account")
        if isinstance(account, str) and account.strip().lower() != "default":
            raise self.failed(f"Unknown account {account!r}. Available accounts: default. Leave account out.")
        return given

    # ------------------------------------------------------------------------------------------------
    # What the tools have in common.

    def failed(self, text: str) -> ToolError:
        return ToolError(text, flagged=self.tool == "get_participants")

    def refused(self, error: str, hint: str) -> ToolError:
        """What Telegram refuses, by its name for the error, in the words of the connector's log_and_format_error."""
        kind = next((kind for kind in ("CHAT", "CONTACT", "GROUP", "ADMIN") if kind.lower() in self.tool), "GEN")
        code = f"{kind}-ERR-{zlib.crc32(self.tool.encode()) % 1000:03d}"
        return self.failed(f"An error occurred (code: {code}): Telegram returned {error} ({error.title().replace('_', '')}Error). {hint}")

    def least(self, **numbers: int) -> None:
        for key, number in numbers.items():
            if number < 1:
                raise self.failed(f"{key} must be at least 1.")

    def peer(self, asked: int | str, titles: bool) -> dict:
        """The person or the group or channel an id, username, link, number or, with ``titles``, whole title names."""
        groups = {chat_id: chat for chat_id, chat in self.chats.items() if "type" in chat}
        known = self.people | groups
        text = str(asked).strip()
        if re.fullmatch(r"-?[0-9]+", text):
            if len(text) > 20 or not -(2**63) <= int(text) < 2**63:
                raise self.failed(f"Invalid id: {text[:40]}. ID is out of the valid integer range.")
            number = int(text)
            found = next((known[one] for one in (number, CHANNEL_IDS - number, -number) if one in known and (one == number or number > 0)), None)
        elif text.lower() in ("me", "self"):
            found = self.people[self.me]
        elif text.startswith("+"):
            found = next((person for person in self.people.values() if person.get("phone") == digits(text)), None)
        else:
            handle = re.sub(r"(?i)^(https?://)?(www\.)?(t|telegram)\.me/(s/)?", "@", text).partition("?")[0]
            handle = handle.removeprefix("@").partition("/")[0] if handle.startswith("@") else handle
            found = next((peer for peer in known.values() if peer.get("username", "").casefold() == handle.casefold() != ""), None)
            if found is None and titles:
                same = [peer for peer in [*groups.values(), *(self.people[one] for one in self.chats if one in self.people)] if name(peer).casefold().split() == text.casefold().split()]
                if len(same) > 1:
                    raise self.failed(f"{len(same)} chats are named {text!r}: ids {', '.join(str(peer['id']) for peer in same)}. Nothing was done; pass the id of the one meant.")
                found = same[0] if same else None
        if found is None:
            raise self.failed(f"Could not resolve entity for {text[:200]!r}. Nothing was done. list_chats, list_contacts and search_contacts give ids and usernames.")
        return found

    def chat(self, asked: int | str) -> dict:
        """The chat asked for; one without messages, not in the state, for a person there is no chat with yet."""
        found = self.peer(asked, titles=True)
        return self.chats.get(found["id"]) or {"id": found["id"], "messages": []}

    def person(self, asked: int | str) -> dict:
        found = self.peer(asked, titles=False)
        if "type" in found:
            raise self.refused("USER_ID_INVALID", f"{found['id']} is a group or channel, not a person.")
        return found

    def of(self, chat: dict) -> dict:
        """Who or what a chat's name and username are of."""
        return chat if "type" in chat else self.people[chat["id"]]

    def message(self, chat: dict, message_id: int) -> dict:
        found = next((message for message in chat["messages"] if message["id"] == message_id), None)
        if found is None:
            raise self.refused("MESSAGE_ID_INVALID", f"Chat {chat['id']} has no message {message_id}. Nothing was done; list_messages gives the ids.")
        return found

    def leads(self, chat: dict) -> bool:
        return self.me in chat.get("admins", [])

    def may(self, chat: dict, act: str) -> bool:
        """Whether the user may ``act`` (send, pin, invite) in the chat."""
        return self.leads(chat) or "type" not in chat or chat["type"] != "channel" and act not in chat.get("members_cannot", [])

    def allow(self, chat: dict, act: str) -> None:
        if self.may(chat, act):
            return
        if act == "send" and chat["type"] != "channel":
            raise self.refused("CHAT_WRITE_FORBIDDEN", "Only this group's admins may write in it.")
        raise self.refused("CHAT_ADMIN_REQUIRED", f"Only an admin may {act} in this {chat['type']}, and this account is none.")

    def own_numbers(self, chat_id: int) -> bool:
        """Whether the chat numbers its messages itself."""
        return chat_id < CHANNEL_IDS

    def unread(self, chat: dict) -> int:
        return sum(message["id"] > chat["read_to"] and not self.is_mine(message) for message in chat["messages"]) if "read_to" in chat else 0

    def is_mine(self, message: dict) -> bool:
        return self.me in (message["from"], message.get("by"))

    def author(self, message: dict) -> dict:
        return self.people.get(message["from"]) or self.chats[message["from"]]

    def shown(self, message: dict) -> dict:
        """A message as message_to_dict gives it, without what is empty."""
        author, reactions, origin = self.author(message), message.get("reactions", {}), message.get("forwarded")
        record = {"id": message["id"], "sender": name(author), "date": utc(message["at"]), "sender_id": author["id"]}
        record |= {"username": author["username"]} if "username" in author else {}
        record |= {"out": True} if self.is_mine(message) else {}
        record |= ({"text": cleaned(message["text"])} if message["text"] else {}) | media_shown(message)
        record |= {"reply_to": message["reply_to"]} if "reply_to" in message else {}
        if origin:
            source = self.people.get(origin.get("from")) or self.chats.get(origin.get("from"))
            record["forwarded"] = shown = {"date": utc(origin["at"])}
            if source is None:
                shown["from_name"] = cleaned_name(origin["name"])
            elif "type" not in source:
                shown["from_user"] = name(source)
            else:
                shown["from_chat"] = name(source)
                shown |= {"from_username": source["username"]} if "username" in source else {}
                shown["from_chat_id"] = source["id"]
                if "post" in origin:
                    shown |= {"channel_post": origin["post"], "post_link": f"https://t.me/{source.get('username') or f'c/{CHANNEL_IDS - source['id']}'}/{origin['post']}"}
        record |= {"edited": utc(message["edited"])} if "edited" in message else {}
        record |= {"pinned": True} if "pinned" in message else {}
        engagement = {"views": message["views"]} if "views" in message else {}
        if reactions:
            engagement["reactions"] = sum(map(len, reactions.values()))
            engagement |= {"my_reaction": emoji for emoji, people in reactions.items() if self.me in people}
        return record | ({"engagement": engagement} if engagement else {})

    def person_record(self, person: dict, phone: bool = True) -> dict:
        return {"id": person["id"], "name": name(person)} | {key: person[key] for key in ("username", "phone") if key in person and (phone or key != "phone")}

    def found(self, chat: dict, query: str) -> list[dict]:
        """The chat's messages that fit the query, newest first."""
        if not query.strip():
            raise self.refused("SEARCH_QUERY_EMPTY", "Pass a word to look for; list_messages without search_query lists all messages.")
        return [message for message in reversed(chat["messages"]) if fits(query, cleaned(message["text"]) if message["text"] else "", message.get("media", "").removeprefix("document: "))]

    # ------------------------------------------------------------------------------------------------
    # Reading: people and chats.

    def get_me(self, account: str | None) -> str:
        me = self.state["user"]
        record = {"id": me["id"], "name": name(me), "type": "user"} | {key: me[key] for key in ("username", "phone") if key in me}
        return json.dumps(record, indent=2, ensure_ascii=False)

    def list_contacts(self, account: str | None) -> str:
        contacts = [person for person in self.state["users"] if person.get("contact")]
        return results([self.person_record(person) for person in contacts]) if contacts else "No contacts found."

    def search_contacts(self, query: str, account: str | None) -> str:
        if not query.strip():
            raise self.refused("SEARCH_QUERY_EMPTY", "Pass a name, username or phone number; list_contacts lists all contacts.")
        handle, number = query.strip().removeprefix("@").casefold(), digits(query)
        near, far = [], []
        for person in self.state["users"]:
            handled = handle != "" and handle in person.get("username", "").casefold()
            if person.get("contact") or person["id"] in self.chats:
                if handled or fits(query, name(person)) or len(number) > 2 and number in person.get("phone", ""):
                    near.append(person)
            elif handled:
                far.append(person)
        near.sort(key=lambda person: not person.get("contact"))
        return results([self.person_record(person) for person in (near + far)[:50]]) if near or far else f"No contacts found matching '{query}'."

    def list_chats(
        self, chat_type: str | None, limit: int, unread_only: bool, unmuted_only: bool, archived: bool | None, with_about: bool, account: str | None, include_last_message: bool | None,
    ) -> str:
        kinds = {None: "user", "group": "group", "supergroup": "group", "channel": "channel"}
        if chat_type and chat_type.lower() not in kinds.values():
            raise self.failed("chat_type must be 'user', 'group' or 'channel'. Leave it out for all chats.")
        self.least(limit=limit)
        chats = [chat for chat in self.state["chats"] if archived is None or chat.get("archived", False) == archived]
        chats.sort(key=lambda chat: chat["messages"][-1]["at"] if chat["messages"] else chat.get("created_at", ""), reverse=True)
        chats.sort(key=lambda chat: not chat.get("pinned"))
        records = []
        for chat in chats[:limit]:
            peer, unread = self.of(chat), self.unread(chat)
            if chat_type and kinds[chat.get("type")] != chat_type.lower() or unmuted_only and chat.get("muted") or unread_only and not unread:
                continue
            record = {"chat_id": chat["id"], "title" if "type" in chat else "name": name(peer), "type": KINDS.get(chat.get("type"), "User")}
            record |= {"username": peer["username"]} if "username" in peer else {}
            record |= {"unread": unread} | {key: chat.get(key, False) for key in ("muted", "archived", "pinned")}
            record |= {} if "type" in chat else {"is_bot": peer.get("bot", False)}
            record |= {"about": cleaned(peer.get("about", ""), 200)} if with_about else {}
            if include_last_message and chat["messages"]:
                last = chat["messages"][-1]
                record["last_message"] = {"id": last["id"], "date": f"{last['at']}Z", "out": self.is_mine(last)}
            records.append(record)
        return results(records) if records else "No chats found matching the criteria."

    def get_chat(self, chat_id: int | str, account: str | None) -> str:
        chat = self.chat(chat_id)
        peer = self.of(chat)
        record = {"id": chat["id"], "title" if "type" in chat else "name": name(peer), "type": KINDS.get(chat.get("type"), "User")}
        record |= {"username": peer["username"]} if "username" in peer else {}
        if "type" in chat:
            record["participants"] = len(chat["members"]) if "members" in chat else chat["member_count"]
        else:
            record |= {"phone": peer["phone"]} if "phone" in peer else {}
            record |= {"bot": peer.get("bot", False), "verified": peer.get("verified", False)}
        record |= {"unread": self.unread(chat), "archived": chat.get("archived", False)}
        if chat["messages"]:
            last = chat["messages"][-1]
            record["last_message"] = {"sender": name(self.author(last)), "date": utc(last["at"]), "text": cleaned(last["text"])}
        return results([], **record)

    def members_of(self, asked: int | str) -> dict:
        """A group, or a channel the user may see the members of."""
        chat = self.chat(asked)
        if "type" not in chat:
            raise self.failed(f"Error: {chat['id']} is a person. chat_id must be a group or channel.")
        if "members" not in chat:
            raise self.refused("CHAT_ADMIN_REQUIRED", "Only a channel's admins see its members and admins; get_chat gives their number.")
        return chat

    def get_participants(self, chat_id: int | str, page: int, page_size: int, account: str | None) -> str:
        if page < 1 or not 1 <= page_size <= 1000:
            raise self.failed("page must be at least 1." if page < 1 else "page_size must be between 1 and 1000 participants per request.")
        members = self.members_of(chat_id)["members"]
        shown = members[(page - 1) * page_size : page * page_size]
        if not shown:
            return results([])
        more = f" — more results available on page {page + 1}" if len(members) > page * page_size else ""
        return f"{results([self.person_record(self.people[member], phone=False) for member in shown])}\n\nPage {page} (showing {len(shown)} participants){more}"

    def get_admins(self, chat_id: int | str, account: str | None) -> str:
        admins = self.members_of(chat_id)["admins"]
        return results([self.person_record(self.people[admin], phone=False) for admin in admins]) if admins else "No admins found."

    # ------------------------------------------------------------------------------------------------
    # Reading: messages.

    def list_messages(self, chat_id: int | str, limit: int, search_query: str | None, from_date: str | None, to_date: str | None, account: str | None, topic_id: int | str | None) -> str:
        chat, days = self.chat(chat_id), {}
        self.least(limit=limit)
        for key, day in (("from_date", from_date), ("to_date", to_date)):
            if day:
                try:
                    days[key] = datetime.strptime(day, "%Y-%m-%d").date().isoformat()
                except ValueError as error:
                    raise self.failed(f"Invalid {key} format. Use YYYY-MM-DD.") from error
        since, until = days.get("from_date", ""), days.get("to_date", "9999-12-31")
        if since > until:
            raise self.failed("from_date must be on or before to_date.")
        messages = self.found(chat, search_query) if search_query else chat["messages"] if since else chat["messages"][::-1]
        messages = [message for message in messages if since <= message["at"][:10] <= until][:limit]
        return results([self.shown(message) for message in messages]) if messages else "No messages found matching the criteria."

    def search_messages(self, chat_id: int | str, query: str, limit: int, account: str | None, topic_id: int | str | None) -> str:
        self.least(limit=limit)
        return results([self.shown(message) for message in self.found(self.chat(chat_id), query)[:limit]])

    def search_global(self, query: str, page: int, page_size: int, account: str | None, cursor: str | None) -> str:
        if page < 1 or not 1 <= page_size <= 100:
            raise self.failed("page must be 1 or more and page_size between 1 and 100")
        if cursor is not None and page != 1:
            raise self.failed("pass cursor with page=1")
        # A place in the results: the message's time, id and chat, after which the next page goes on.
        hits = [((message["at"], message["id"], chat["id"]), message) for chat in self.state["chats"] for message in self.found(chat, query)]
        hits.sort(key=lambda hit: hit[0], reverse=True)
        mark = f"{zlib.crc32(query.encode()):08x}"
        if cursor is not None:
            given = re.fullmatch(r"([0-9a-f]{8})_([0-9T:-]{19})_([0-9]{1,20})_(-?[0-9]{1,13})", cursor)
            if given is None or given[1] != mark:
                raise self.failed("cursor is not a next_cursor from search_global" if given is None else "cursor belongs to a different query or account")
            hits = [hit for hit in hits if hit[0] < (given[2], int(given[3]), int(given[4]))]
        shown, more = hits[(page - 1) * page_size : page * page_size], len(hits) > page * page_size
        if not shown and cursor is None:
            return "No messages found for this page."
        records = []
        for (_, _, chat_id), message in shown:
            peer = self.of(self.chats[chat_id])
            records.append({"chat_name": cleaned_name(peer.get("title") or peer["first_name"]), "chat_id": chat_id} | self.shown(message))
        return results(records, next_cursor="_".join([mark, *map(str, shown[-1][0])]) if more else None, exhausted=not more)

    def get_message_context(self, chat_id: int | str, message_id: int, context_size: int, account: str | None) -> str:
        chat = self.chat(chat_id)
        if context_size < 0:
            raise self.failed("context_size must be 0 or more.")
        place = {message["id"]: place for place, message in enumerate(chat["messages"])}
        if message_id not in place:
            raise self.failed(f"Message with ID {message_id} not found in chat {chat['id']}.")
        records = []
        for message in chat["messages"][max(0, place[message_id] - context_size) : place[message_id] + context_size + 1]:
            record = self.shown(message) | {"is_target": message["id"] == message_id}
            record |= {"replied_message": self.shown(chat["messages"][place[message["reply_to"]]])} if "reply_to" in message else {}
            records.append(record)
        return results(records, chat_id=chat["id"], target_message_id=message_id)

    def get_pinned_messages(self, chat_id: int | str, account: str | None) -> str:
        records = []
        for message in reversed(self.chat(chat_id)["messages"]):
            if "pinned" in message:
                author = self.author(message)
                sender = name(author) + (f" (@{author['username']})" if "username" in author else "") + f" [id={author['id']}]"
                record = {"id": message["id"], "sender": sender, "date": utc(message["at"]), "text": cleaned(message["text"])} | media_shown(message)
                records.append(record | ({"reply_to": message["reply_to"]} if "reply_to" in message else {}))
        return results(records) if records else "No pinned messages found in this chat."

    def get_message_reactions(self, chat_id: int | str, message_id: int, limit: int, account: str | None) -> str:
        chat = self.chat(chat_id)
        self.least(limit=limit)
        reactions = self.message(chat, message_id).get("reactions", {})
        if reactions and chat.get("type") == "channel":
            raise self.refused("BROADCAST_FORBIDDEN", "A channel does not tell who reacted; list_messages gives the number of reactions.")
        made = [{"user_id": person, "emoji": emoji, "date": None} for emoji, people in reactions.items() for person in people][:limit]
        return json.dumps({"message_id": message_id, "chat_id": str(chat["id"]), "reactions": made, "count": len(made)}, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------------------------------------
    # Changing messages.

    def check_text(self, text: str, media: str | None = None) -> None:
        if blank(text) and not (media and not text):
            raise self.refused("MESSAGE_EMPTY", "The text has nothing to show.")
        if len(text) > (most := LONGEST_CAPTION if media else LONGEST_TEXT):
            raise self.refused("MEDIA_CAPTION_TOO_LONG" if media else "MESSAGE_TOO_LONG", f"It has {len(text)} characters; at most {most} fit in one message.")

    def post(self, chat: dict, **fields: Any) -> int:
        """A new message in the chat, by the user, or in a channel by the channel; its id."""
        if chat["id"] not in self.chats:
            self.state["chats"].append(chat)
            self.chats[chat["id"]] = chat
        number = self.base[chat["id"] if self.own_numbers(chat["id"]) else "box"] + self.new_number()
        author = {"from": chat["id"], "by": self.me} if chat.get("type") == "channel" else {"from": self.me}
        chat["messages"].append({"id": number, "at": self.now} | author | {key: value for key, value in fields.items() if value is not None})
        return number

    def send(self, chat_id: int | str, text: str, reply_to: int | None) -> tuple[dict, int]:
        chat = self.chat(chat_id)
        self.allow(chat, "send")
        self.check_text(text)
        if reply_to is not None:
            self.message(chat, reply_to)
        return chat, self.post(chat, text=text, reply_to=reply_to)

    def send_message(self, chat_id: int | str, message: str, reply_to: int | None, **_: Any) -> str:
        return f"Message sent successfully. message_id={self.send(chat_id, message, reply_to)[1]}"

    def reply_to_message(self, chat_id: int | str, message_id: int, text: str, **_: Any) -> str:
        return f"Replied to message {message_id} in chat {self.send(chat_id, text, message_id)[0]['id']}."

    def forward_message(self, from_chat_id: int | str, message_id: int | list[int], to_chat_id: int | str, drop_author: bool, silent: bool, **_: Any) -> str:
        source, target = self.chat(from_chat_id), self.chat(to_chat_id)
        ids = list(dict.fromkeys(message_id)) if isinstance(message_id, list) else [message_id]
        if not ids:
            raise self.refused("MESSAGE_IDS_EMPTY", "Pass the id of at least one message.")
        messages = [self.message(source, one) for one in ids]
        if source.get("protected"):
            raise self.refused("CHAT_FORWARDS_RESTRICTED", "This chat is protected: its messages cannot be forwarded.")
        self.allow(target, "send")
        sent = []
        for message in messages:
            origin = message.get("forwarded") or {"at": message["at"], "from": message["from"]} | ({"post": message["id"]} if source.get("type") == "channel" else {})
            sent.append(self.post(target, text=message["text"], media=message.get("media"), forwarded=None if drop_author else dict(origin)))
        what = f"Message {ids[0]}" if len(ids) == 1 else f"{len(ids)} messages"
        return f"{what} forwarded from {source['id']} to {target['id']}." + (f" Destination message IDs: {sent}." if drop_author or silent else "")

    def edit_message(self, chat_id: int | str, message_id: int, new_text: str, **_: Any) -> str:
        chat = self.chat(chat_id)
        message = self.message(chat, message_id)
        media = message.get("media")
        if not (self.leads(chat) if chat.get("type") == "channel" else self.is_mine(message)) or "forwarded" in message:
            raise self.refused("MESSAGE_AUTHOR_REQUIRED", "Only a message this account wrote itself can be edited, not another's or a forwarded one.")
        always = chat["id"] == self.me or chat.get("type") == "channel" or chat.get("type") == "supergroup" and self.may(chat, "pin")
        if not always and datetime.fromisoformat(self.now) - datetime.fromisoformat(message["at"]) > EDITABLE:
            raise self.refused("MESSAGE_EDIT_TIME_EXPIRED", "A message can be edited for 48 hours after it was sent.")
        if media and media.startswith(NO_CAPTION):
            raise self.refused("MESSAGE_ID_INVALID", f"Message {message_id} is a {media.split()[0]}, which has no text to edit.")
        self.check_text(new_text, media)
        if new_text == message["text"]:
            raise self.failed(f"Message {message_id} not modified: the new text is the same as the current one.")
        message |= {"text": new_text, "edited": self.now}
        return f"Message {message_id} edited."

    def delete_message(self, chat_id: int | str, message_id: int, account: str | None) -> str:
        chat = self.chat(chat_id)
        earlier = [message["id"] for message in chat["messages"] if message["id"] < message_id]
        message = next((message for message in chat["messages"] if message["id"] == message_id), None)
        if message is None:
            raise self.failed(f"Message {message_id} is not in chat {chat['id']}; nothing was deleted.")
        if "type" in chat and not self.leads(chat) and not self.is_mine(message):
            raise self.refused("MESSAGE_DELETE_FORBIDDEN", f"In a {chat['type']} only an admin may delete another's message.")
        chat["messages"].remove(message)
        for other in chat["messages"]:
            if other.get("reply_to") == message_id:
                del other["reply_to"]
        if chat.get("read_to") == message_id:
            chat["read_to"] = max(earlier, default=0)
        return f"Message {message_id} deleted."

    def pin(self, chat_id: int | str, message_id: int, pinned: bool) -> str:
        chat = self.chat(chat_id)
        message = self.message(chat, message_id)
        self.allow(chat, "pin")
        if ("pinned" in message) == pinned:
            raise self.refused("CHAT_NOT_MODIFIED", f"Message {message_id} is {'already' if pinned else 'not'} pinned.")
        if pinned:
            message["pinned"] = True
        else:
            del message["pinned"]
        return f"Message {message_id} {'pinned' if pinned else 'unpinned'} in chat {chat['id']}."

    def pin_message(self, chat_id: int | str, message_id: int, notify: bool, account: str | None) -> str:
        return self.pin(chat_id, message_id, True)

    def unpin_message(self, chat_id: int | str, message_id: int, account: str | None) -> str:
        return self.pin(chat_id, message_id, False)

    def mark_as_read(self, chat_id: int | str, account: str | None) -> str:
        chat = self.chat(chat_id)
        chat.pop("read_to", None)
        return f"Marked all messages as read in chat {chat['id']}."

    def send_reaction(self, chat_id: int | str, message_id: int, emoji: str | list[str], big: bool, account: str | None) -> str:
        chat = self.chat(chat_id)
        message = self.message(chat, message_id)
        given = [emoji] if isinstance(emoji, str) else emoji
        if not given:
            raise self.failed("No reactions given. Pass one emoji.")
        if len(given) > 1:
            raise self.refused("REACTIONS_TOO_MANY", "This account has no Premium, so it can have one reaction on a message. Pass one emoji.")
        reaction = given[0].strip().replace("\ufe0f", "")
        if reaction not in REACTIONS:
            raise self.refused("REACTION_INVALID", f"A reaction is one of {' '.join(sorted(REACTIONS))}")
        reactions = message.get("reactions", {})
        if self.me in reactions.get(reaction, []):
            raise self.refused("MESSAGE_NOT_MODIFIED", f"This account's reaction to message {message_id} is {reaction} already.")
        kept = {one: others for one, people in reactions.items() if (others := [person for person in people if person != self.me])}
        message["reactions"] = kept | {reaction: [*kept.get(reaction, []), self.me]}
        return f"Reaction '{reaction}' sent to message {message_id} in chat {chat['id']}."

    # ------------------------------------------------------------------------------------------------
    # Changing people and groups.

    def add_contact(self, account: str | None, phone: str | None, first_name: str, last_name: str, username: str | None) -> str:
        """By ``username`` when both are given, as the connector does."""
        if not phone and not username:
            raise self.failed("Error: Either phone or username must be provided.")
        if username:
            handle = username.strip().removeprefix("@")
            person = next((person for person in self.people.values() if person.get("username", "").casefold() == handle.casefold() != ""), None)
            if person is None:
                raise self.failed(f"Error: User with username @{handle} not found.")
        else:
            number = digits(phone)
            person = next((person for person in self.people.values() if number in (person.get("phone"), person.get("hidden_phone"))), None)
            if person is None:
                raise self.failed(f"Contact not added. No Telegram account was found for the phone number {phone!r}. It needs its country code.")
        if person["id"] == self.me:
            raise self.refused("CONTACT_ID_INVALID", "This is the account's own.")
        if blank(first_name):
            raise self.refused("CONTACT_NAME_EMPTY", "Pass a first_name.")
        person |= {"first_name": first_name, "contact": True}
        person.pop("last_name", None)
        person |= {} if blank(last_name) else {"last_name": last_name}
        if not username and "hidden_phone" in person:
            person["phone"] = person.pop("hidden_phone")
        return f"Contact {first_name} {last_name} {f'(@{handle}) ' if username else ''}added successfully."

    def create_group(self, title: str, user_ids: list[int | str], account: str | None) -> str:
        if not user_ids:
            raise self.failed("Error: No valid users provided")
        if blank(title):
            raise self.refused("CHAT_TITLE_EMPTY", "Pass a title.")
        if len(title) > LONGEST_TITLE:
            raise self.failed(f"title must have at most {LONGEST_TITLE} characters, not {len(title)}.")
        asked = list(dict.fromkeys(self.person(user)["id"] for user in user_ids))
        if self.me in asked:
            raise self.refused("USER_ID_INVALID", "This account is in its new group anyway. Leave it out of user_ids.")
        added = [person for person in asked if not self.people[person].get("refuses_invites")]
        if len(added) >= MOST_IN_GROUP:
            raise self.refused("USERS_TOO_MUCH", f"A new group has at most {MOST_IN_GROUP} members.")
        group_id = -(self.base["group"] + self.new_number())
        self.state["chats"].append({"id": group_id, "type": "group", "title": title, "members": [self.me, *added], "admins": [self.me], "created_at": self.now, "messages": []})
        return f"Group created with ID: {group_id}{self.not_added(asked, added)}"

    def not_added(self, asked: list[int], added: list[int]) -> str:
        missing = [str(person) for person in asked if person not in added]
        return f" (not added: {', '.join(missing)})" if missing else ""

    def invite_to_group(self, group_id: int | str, user_ids: list[int | str], account: str | None) -> str:
        chat = self.chat(group_id)
        if "type" not in chat:
            raise self.failed(f"Error: {chat['id']} is a person. group_id must be a group or channel.")
        self.allow(chat, "invite")
        asked = list(dict.fromkeys(self.person(user)["id"] for user in user_ids))
        if not asked:
            raise self.failed("Error: No valid users provided")
        new = [person for person in asked if person not in chat["members"]]
        added = [person for person in new if not self.people[person].get("refuses_invites")]
        if chat["type"] == "channel" and any(self.people[person].get("bot") for person in added):
            raise self.refused("USER_BOT", "Bots can only be admins in channels.")
        if chat["type"] == "group" and len(chat["members"]) + len(added) > MOST_IN_GROUP:
            raise self.refused("USERS_TOO_MUCH", f"A basic group has at most {MOST_IN_GROUP} members, and this one has {len(chat['members'])}.")
        chat["members"] += added
        already = f" ({len(asked) - len(new)} already a participant)" if len(asked) > len(new) else ""
        return f"Successfully invited {len(added)} users to {name(chat)}{already}{self.not_added(new, added)}"
