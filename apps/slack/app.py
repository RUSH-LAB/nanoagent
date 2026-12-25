"""Slack, through the connector slack-mcp-server.

The tools, their schemas (connector.json, its tools/list), what they return and their errors are those of
https://github.com/korotovsky/slack-mcp-server at v1.3.0 (pkg/server/server.go, pkg/handler/, pkg/provider/api.go,
pkg/text/text_processor.go; MIT, see LICENSE), signed in as a person with a user OAuth token (xoxp), with posting,
reactions, attachments and marking as read turned on. It is not Slack's own server, whose tools cannot be read without an
account. Left out are its saved_ tools, which need a browser's session, and its two MCP resources. Where a tool does less
than its description says, so does this one: see the comments "The description".

What Slack itself does follows its documentation, under https://docs.slack.dev/reference/methods/:

  * conversations.history, conversations.replies: what a person may read; order, time ranges and pages; a thread's
    replies are read with the second only;
  * chat.postMessage, reactions.add, reactions.remove, conversations.mark, .join and .leave, usergroups.create, .update
    and .users.update, files.info: who may do what, and the errors;
  * users.conversations, conversations.list: what a listed channel has; chat.getPermalink: a permalink;
  * search.messages, slack.com/help/articles/202528808-Search-in-Slack and Slack's own skill slack-search
    (github.com/slackapi/slack-skills-plugin): the search words and modifiers;
  * docs.slack.dev/messaging/formatting-message-text: links, mentions, and & < > written &amp; &lt; &gt;.

Where neither documents anything, the choice made here is this:

  * now is the start of the run's date in ``zone``, in which every date and range of days is counted: "1d" holds only what
    was posted in the run;
  * a search finds whole words of messages, whatever their case, newest first; before: and after: leave out their own day;
    a modifier not in MODIFIERS, IS or HAS is an error. Everything is found at once, and each match is shown;
  * posting to a person's id opens the direct message with them;
  * one may react in a public channel one has not joined; any well-formed emoji name exists; a private channel one is not in
    is not found; a direct message, of two or more, cannot be left;
  * a posted markdown message reads back with its headings' marks gone and **bold** as *bold*;
  * one's own messages are unread in channels and group messages, as the connector counts all that is after last_read, and not
    in a direct message, which Slack counts;
  * blocks are BLOCKS, without buttons, menus or other types: any other is ``invalid_blocks``;
  * a thread's first message comes back even when it is before the range of days asked for;
  * anyone may manage user groups; a limit below 1 is ``invalid_arguments``, one above the most is the most; joining and
    leaving leave no notice.

The data file: ``user``, the id of the person whose account it is; ``zone``, their IANA zone; ``workspace``, its address
(https://example.slack.com); ``users``, everyone: {id, name, real_name, email}, maybe display_name, title, deleted and
is_bot; ``conversations``; maybe ``files`` and ``usergroups``. A conversation is {id, type (TYPES), members, messages}, with a
``name`` unless it is direct, and maybe topic, purpose, general, archived, external (shared with another organization) and
last_read (none: never opened). A message is {at, user, text}, its ``at`` local to ``zone`` (2026-12-21T09:14:05) and its text
as Slack keeps it (<@U07ANA00001>, <https://example.com|a link>, &amp;); maybe with ``replies``, messages without replies;
``reactions``, {emoji: [user ids]}; ``files``, file ids; and ``subtype``, a NOTICES. A file is {id, name, mimetype} with its
``text`` or, when it is not text, its ``base64``; no images. A user group is {id, name, handle, users, created, updated},
maybe with description, channels, disabled and external.

What calls leave in it: a posted message has, instead of ``at``, its ``number``, and its text as it was sent, with its
``format``, or ``blocks``; last_read is the ts read up to. Such data loads again, as a verifier's expected state does: numbers
start at 1 and differ, and a new post's is above them all. There a message's ``at`` may also be the start of the run's date.
"""

import base64
import binascii
import json
import math
import re
import zoneinfo
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta

from apps import App, ToolError, problem

TYPES = ("public_channel", "private_channel", "im", "mpim")
# The messages Slack writes itself, which the connector calls activity.
NOTICES = ("channel_join", "channel_leave", "channel_topic", "channel_purpose", "channel_name")
MESSAGE_COLUMNS = ("MsgID", "UserID", "UserName", "RealName", "Channel", "ThreadTs", "Text", "Time", "Permalink", "Reactions", "BotName", "FileCount", "AttachmentIDs", "HasMedia", "Cursor")
CHANNEL_COLUMNS = ("ID", "Name", "Topic", "Purpose", "MemberCount", "Cursor")
UNREAD_COLUMNS = ("ChannelID", "ChannelName", "ChannelType", "UnreadCount", "LastRead", "Latest")
USER_COLUMNS = ("UserID", "UserName", "RealName", "DisplayName", "Email", "Title", "DMChannelID")
GROUP_COLUMNS = ("id", "name", "handle", "description", "user_count", "is_external", "date_create", "date_update")
# The search modifiers the connector tells from words, in the order it writes them.
FILTERS = ("is", "in", "from", "with", "before", "after", "on", "during")
MODIFIERS = {*FILTERS, "has", "hasmy", "to", "creator", "type"}
IS, HAS = ("thread",), ("link", "file")
MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december")
MONTH = {name[:length]: number for number, name in enumerate(MONTHS, 1) for length in (3, len(name))} | {"sept": 9}
TEXTUAL = {"application/json", "application/xml", "application/javascript", "application/x-yaml", "application/x-sh"}
MOST_ATTACHED = 5 * 1024 * 1024
MOST_POSTED = 40000
TS = re.compile(r"\d{10}\.\d{6}", re.ASCII)
EMOJI = re.compile(r"[a-z0-9_+'-]+(::skin-tone-[2-6])?", re.ASCII)
HANDLE = re.compile(r"[a-z0-9._-]+", re.ASCII)
# What Slack does not escape in a text: a mention, a link, and what is escaped already.
MARKUP = re.compile(r"<(?:@[UW][A-Z0-9]+(?:\|[^<>]*)?|#C[A-Z0-9]+(?:\|[^<>]*)?|![^<>]+|(?:https?://|mailto:)[^<>]+)>|&(?:amp|lt|gt);")
BLANKS = " \t\n\r"


def data_schema() -> dict:
    text, flag, texts = {"type": "string"}, {"type": "boolean"}, {"type": "array", "items": {"type": "string"}}

    def record(required: dict, **optional: dict) -> dict:
        return {"type": "object", "properties": required | optional, "required": list(required), "additionalProperties": False}

    def listed(item: dict) -> dict:
        return {"type": "array", "items": item}

    said = {"at": text, "number": {"type": "integer"}, "reactions": {"type": "object", "additionalProperties": texts}, "files": texts, "format": {"enum": ["text/markdown", "text/plain"]}, "blocks": text}
    message = record({"user": text, "text": text}, **said, replies=listed(record({"user": text, "text": text}, **said)), subtype={"enum": list(NOTICES)})
    return record(
        {
            "user": text, "zone": text, "workspace": text,
            "users": listed(record({"id": text, "name": text, "real_name": text, "email": text}, display_name=text, title=text, deleted=flag, is_bot=flag)),
            "conversations": listed(record({"id": text, "type": {"enum": list(TYPES)}, "members": texts, "messages": listed(message)}, name=text, topic=text, purpose=text, general=flag, archived=flag, external=flag, last_read=text)),
        },
        files=listed(record({"id": text, "name": text, "mimetype": text}, text=text, base64=text)),
        usergroups=listed(record({"id": text, "name": text, "handle": text, "users": texts, "created": text, "updated": text}, description=text, channels=texts, disabled=flag, external=flag)),
    )


DATA = data_schema()


def blocks_schema() -> dict:
    text, flag, whole = {"type": "string"}, {"type": "boolean"}, {"type": "integer"}

    def typed(kind: str, required: dict, **optional: dict) -> dict:
        properties = {"type": {"enum": [kind]}} | required
        return {"type": "object", "properties": properties | optional, "required": list(properties), "additionalProperties": False}

    def listed(*items: dict) -> dict:
        return {"type": "array", "items": {"anyOf": list(items)}}

    plain, marked = typed("plain_text", {"text": text}, emoji=flag), typed("mrkdwn", {"text": text}, verbatim=flag)
    either, style = {"anyOf": [plain, marked]}, {"type": "object", "additionalProperties": flag}
    told = {"elements": listed(
        typed("text", {"text": text}, style=style), typed("link", {"url": text}, text=text, unsafe=flag, style=style), typed("broadcast", {"range": {"enum": ["here", "channel", "everyone"]}}),
        # The connector's texts leave these out.
        typed("user", {"user_id": text}, style=style), typed("channel", {"channel_id": text}, style=style), typed("usergroup", {"usergroup_id": text}, style=style), typed("emoji", {"name": text}, unicode=text, style=style),
    )}
    section = typed("rich_text_section", told)
    rich = listed(
        section, typed("rich_text_list", {"style": {"enum": ["bullet", "ordered"]}, "elements": listed(section)}, indent=whole, offset=whole, border=whole),
        typed("rich_text_quote", told, border=whole), typed("rich_text_preformatted", told, border=whole, language=text),
    )
    image, fields = {"image_url": text, "alt_text": text}, {"type": "array", "items": either}
    return listed(
        typed("header", {"text": plain}, block_id=text), typed("divider", {}, block_id=text), typed("image", image, title=plain, block_id=text),
        typed("section", {"text": either}, fields=fields, block_id=text, expand=flag), typed("section", {"fields": fields}, block_id=text, expand=flag),
        typed("context", {"elements": listed(plain, marked, typed("image", image))}, block_id=text), typed("rich_text", {"elements": rich}, block_id=text),
    )


BLOCKS = blocks_schema()


# ----------------------------------------------------------------------------------------------------
# Go, as the connector's answers show it.


def csv(columns: tuple[str, ...], rows: list[dict]) -> str:
    """The rows as Go's encoding/csv writes them, the header first; a column a row does not have is empty."""

    def cell(value) -> str:
        value = str(value).lower() if isinstance(value, bool) else str(value)
        quoted = value == r"\." or value[:1].isspace() or any(mark in value for mark in ',"\r\n')
        return '"' + value.replace('"', '""') + '"' if quoted else value

    return "".join(",".join(map(cell, line)) + "\n" for line in (columns, *([row.get(column, "") for column in columns] for row in rows)))


def quoted(value: str) -> str:
    """A text as Go's %q writes it."""
    return json.dumps(value, ensure_ascii=False)


def dumped(value: dict) -> str:
    """JSON as Go's json.Marshal writes it."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return text.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")


def number(text: str) -> int | None:
    """Go's strconv.Atoi, None where it fails."""
    return int(text) if re.fullmatch(r"[+-]?\d{1,18}", text, re.ASCII) else None


def encoded(text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def decoded(cursor: str) -> str | None:
    try:
        return base64.b64decode(cursor, validate=True).decode()
    except (binascii.Error, ValueError):
        return None


def panic(tool: str, start: int, end: int) -> ToolError:
    """What a limit below zero does to the connector."""
    return ToolError(f"panic recovered in {tool} tool handler: runtime error: slice bounds out of range [{f'{start}:{end}' if end >= 0 else f':{end}'}]")


# ----------------------------------------------------------------------------------------------------
# Texts.


def escaped(text: str) -> str:
    """A posted text as Slack keeps it."""
    kept, at = [], 0
    for mark in [*MARKUP.finditer(text), None]:
        between = text[at : mark.start() if mark else len(text)]
        kept += [between.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), mark[0] if mark else ""]
        at = mark.end() if mark else at
    return "".join(kept)


def unescaped(text: str) -> str:
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


def cleaned(text: str) -> str:
    """A text as the connector prints it (ProcessText): links spelled out, control characters gone, spaces single."""
    for link, address, label in (
        (r"<(https?://[^>|]+)\|([^>]+)>", 1, 2),
        (r"\[([^\]]+)\]\((https?://[^)]+)\)", 2, 1),
        (r"""<a\s+href=["']([^"']+)["'][^>]*>([^<]+)</a>""", 1, 2),
    ):
        for found in list(re.finditer(link, text, re.ASCII)):
            last = not text[text.rfind(found[0]) + len(found[0]) :].strip()
            text = text.replace(found[0], f"{found[address]} - {found[label]}" + ("" if last else ","), 1)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufeff\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", text)
    return re.sub(r"[ \t]+", " ", text).strip()


def blocks_of(text: str) -> list[dict]:
    """Slack's blocks from their JSON, when they are BLOCKS and no text in them is empty."""
    try:
        blocks = json.loads(text)
        if not isinstance(blocks, list):
            raise ToolError("blocks must be valid Slack Block Kit JSON: blocks must be an array of objects")
        if len(blocks) > 50 or problem(BLOCKS, blocks, "blocks", {}) or re.search(r'"(text": ""|fields": \[\])', json.dumps(blocks)):
            raise ToolError("invalid_blocks")
    except RecursionError as error:
        raise ToolError("invalid_blocks") from error
    except ValueError as error:
        # After the colon the words are ours, here and above: the connector gives Go's.
        raise ToolError(f"blocks must be valid Slack Block Kit JSON: {error}") from error
    return blocks


def blocks_text(value) -> str:
    """What the connector reads of blocks (BlocksToText): the texts of headers, sections, contexts and rich texts."""
    if not isinstance(value, dict):
        return ""

    def inner(key: str, joint: str) -> str:
        items = value.get(key, [])
        return joint.join(filter(None, map(blocks_text, items if isinstance(items, list) else [])))

    kind, text = value.get("type"), value.get("text")
    if kind in ("header", "section"):
        return " ".join(filter(None, (blocks_text(text), inner("fields", " "))))
    if kind in ("rich_text", "rich_text_list", "context"):
        return inner("elements", " ")
    if kind in ("rich_text_section", "rich_text_quote", "rich_text_preformatted"):
        return inner("elements", "")
    if kind == "broadcast":
        return f"@{value.get('range')}"
    shown = text or (value.get("url") if kind == "link" else "")
    return shown if kind in ("plain_text", "mrkdwn", "text", "link") and isinstance(shown, str) else ""


def stored(message: dict) -> str:
    """A message's text as Slack keeps it, of the data's or a posted one."""
    text = message["text"]
    if "blocks" in message and not text:
        text = " ".join(filter(None, map(blocks_text, blocks_of(message["blocks"]))))
    if message.get("format") == "text/markdown":
        text = re.sub(r"(?m)^#{1,6} +", "", text)
        text = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", r"*\2*", text)
    return text if "at" in message else escaped(text)


# ----------------------------------------------------------------------------------------------------
# Dates and searches.


def flexible_date(text: str) -> tuple[date, bool] | None:
    """The date a filter names and whether it names a whole month, None where the connector (parseFlexibleDate) cannot
    tell. "today", "yesterday", "tomorrow" and "N days ago" are the caller's."""
    text = text.strip()
    for form, order in (
        (r"(\d{4})([-/])(\d\d)\2(\d\d)", (1, 3, 4)), (r"(\d\d)([-/])(\d\d)\2(\d{4})", (4, 1, 3)), (r"(\d\d)([-/])(\d\d)\2(\d{4})", (4, 3, 1)),
        (r"(?!sept )([a-z]+) +(\d{1,2}), +(\d{4})", (3, 1, 2)), (r"(\d{1,2})[-\s]+([a-z]+)[-\s]+(\d{4})", (3, 2, 1)),
        (r"([a-z]+)[-\s]+(\d{1,2})[-\s]+(\d{4})", (3, 1, 2)), (r"(\d{4})[-\s]+([a-z]+)[-\s]+(\d{1,2})", (1, 2, 3)),
        (r"(\d{4})\s+([a-z]+)", (1, 2)), (r"([a-z]+)\s+(\d{4})", (2, 1)),
    ):
        if found := re.fullmatch(form, text, re.ASCII | re.IGNORECASE):
            year, month, *day = (found[place] for place in order)
            month = int(month) if month.isdigit() else MONTH.get(month.lower(), 0)
            try:
                return date(int(year), month, int(day[0]) if day else 1), not day
            except ValueError:
                continue
    return None


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.casefold())


class Slack(App):
    # ------------------------------------------------------------------------------------------------
    # The data.

    def check_state(self) -> None:
        state = self.state
        if wrong := problem(DATA, state, "the data", {}):
            raise ValueError(wrong)

        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(wrong)

        def index(items: list[dict], form: str, what: str) -> dict[str, dict]:
            for item in items:
                need(re.fullmatch(form, item["id"], re.ASCII) is not None, f"{item['id']!r} is not the id of a {what}")
            found = {item["id"]: item for item in items}
            need(len(found) == len(items), f"two {what}s have the same id")
            return found

        def different(texts: list[str], what: str) -> None:
            need(len(set(texts)) == len(texts), f"{what} must be different: {', '.join(texts)}")

        try:
            zone = zoneinfo.ZoneInfo(state["zone"])
        except (OSError, ValueError, zoneinfo.ZoneInfoNotFoundError) as error:
            raise ValueError(f"{state['zone']!r} is not an IANA time zone") from error
        need(re.fullmatch(r"https://[a-z0-9-]+\.slack\.com", state["workspace"]) is not None, f"{state['workspace']!r} is not https://<name>.slack.com")
        self.now = datetime.combine(self.today, time(), zone)
        self.people = index(state["users"], r"[UW][A-Z0-9]{2,}", "user")
        self.conversations = index(state["conversations"], r"[CGD][A-Z0-9]{2,}", "conversation")
        self.files = index(state.get("files", []), r"F[A-Z0-9]{2,}", "file")
        self.groups = index(state.get("usergroups", []), r"S[A-Z0-9]{2,}", "user group")

        def known(ids: list[str], what: str) -> None:
            different(ids, what)
            need(set(ids) <= set(self.people), f"{what} are not all in users: {', '.join(ids)}")

        me = self.people.get(state["user"])
        need(me is not None and not me.get("deleted") and not me.get("is_bot"), "user must be the id of a person in users")
        channels = [item for item in state["conversations"] if item["type"].endswith("channel")]
        names, handles = [item["name"] for item in state["users"]], [item["handle"] for item in self.groups.values()]
        for name in [*names, *handles]:
            need(HANDLE.fullmatch(name) is not None, f"{name!r} is not a username or a handle")
        for item in state["users"]:
            need(item["real_name"].strip() != "", f"{item['id']} has no real name")
        need(all("name" in item for item in channels), "a channel must have a name")
        different([*names, *handles, *(item["name"] for item in channels)], "the names of users, channels and user groups")
        different([item["name"] for item in self.groups.values()], "the names of user groups")
        need([item["type"] for item in state["conversations"] if item.get("general")] == ["public_channel"], "one public channel, and no other, must be general")
        need(any(item.get("general") and state["user"] in item["members"] for item in state["conversations"]), "the user must be in the general channel")
        different([" ".join(sorted(item["members"])) for item in state["conversations"] if item["type"] == "im"], "the members of direct messages")

        attached, everything = set(), []
        for item in state["conversations"]:
            where, kind = item["id"], item["type"]
            need(where[0] in {"im": "D"}.get(kind, "CG"), f"{where} is not the id of a {kind}")
            known(item["members"], f"{where}'s members")
            need(bool(item["members"]), f"{where} has no members")
            if kind.endswith("channel"):
                need(re.fullmatch(r"[^\sA-Z.,#@<>|&]{1,80}", item["name"]) is not None, f"{item['name']!r} is not a channel's name")
            else:
                need(not {"name", "topic", "purpose", "general", "archived", "external"} & set(item), f"{where} is a direct message: it has only id, type, members, messages and last_read")
                need(state["user"] in item["members"] and (len(item["members"]) <= 2 if kind == "im" else len(item["members"]) > 2), f"{where} must have the user and {'one other' if kind == 'im' else 'at least two others'}")
            if "last_read" in item and not TS.fullmatch(item["last_read"]):
                self.seconds(item["last_read"])
            need("last_read" not in item or state["user"] in item["members"], f"{where} has last_read, and the user is not in it")
            told = [part for message in item["messages"] for part in (message, *message.get("replies", []))]
            everything += told
            for message in told:
                known([message["user"]], f"{where}'s authors")
                need(("at" in message) != ("number" in message), f"a message in {where} must have at")
                need(message.get("number", 1) > 0, f"a message in {where} has a number below 1")
                need(kind.endswith("channel") or {message["user"], *(user for users in message.get("reactions", {}).values() for user in users)} <= set(item["members"]), f"{where} is a direct message, with a message or a reaction of someone who is not in it")
                need(kind.endswith("channel") or "subtype" not in message, f"{where} is a direct message, which has no notices")
                need("at" not in message or not {"format", "blocks"} & set(message), f"a message in {where} has a posted one's format or blocks")
                if "at" in message:
                    self.seconds(message["at"], posted=True)
                    rest = MARKUP.sub("", message["text"])
                    need(not re.search(r"[<>&]", rest), f"a text in {where} must write &, < and > as &amp;, &lt; and &gt;: {message['text']!r}")
                    known(sorted(set(re.findall(r"<@(\w+)", message["text"]))), f"the people a text in {where} mentions")
                    need(set(re.findall(r"<#(\w+)", message["text"])) <= set(self.conversations), f"a text in {where} mentions a channel that does not exist")
                try:
                    blocks_of(message.get("blocks", "[]"))
                except ToolError as error:
                    raise ValueError(f"the blocks of a message in {where}: {error}") from error
                need(bool(message["text"].strip() or message.get("files") or "blocks" in message), f"a message in {where} is empty")
                need(set(message.get("files", [])) <= set(self.files), f"a message in {where} has a file that is not in files")
                different(message.get("files", []), f"the files of a message in {where}")
                attached |= set(message.get("files", []))
                for emoji, users in message.get("reactions", {}).items():
                    need(EMOJI.fullmatch(emoji) is not None and bool(users), f"{emoji!r} in {where} is not an emoji's name, or nobody reacted with it")
                    known(users, f"those who reacted with {emoji} in {where}")
            different([self.ts(message) for message in told], f"the times of messages in {where}")
            for message in item["messages"]:
                need(not (message.get("subtype") and message.get("replies")), f"a notice in {where} has replies")
                need(all(self.ts(message) < self.ts(reply) for reply in message.get("replies", [])), f"a reply in {where} is before its message")
        numbers = [message["number"] for message in everything if "number" in message]
        need(len(set(numbers)) == len(numbers), "the numbers of messages must be different")
        # The number whose ts an ``at`` of the start of today has is 100.
        self.highest = max([0, *numbers, *(100 for message in everything if message.get("at") == f"{self.today}T00:00:00")])
        need(attached == set(self.files), f"files in no message: {', '.join(sorted(set(self.files) - attached))}")
        for item in self.files.values():
            textual = item["mimetype"].startswith("text/") or item["mimetype"] in TEXTUAL
            need(not item["mimetype"].startswith("image/"), f"{item['id']} is an image, which the app cannot show")
            need({"text", "base64"} & set(item) == {"text" if textual else "base64"}, f"{item['id']} must have its {'text' if textual else 'base64'}, and only that")
            base64.b64decode(item.get("base64", ""), validate=True)
        for item in self.groups.values():
            known(item["users"], f"{item['id']}'s users")
            need(set(item.get("channels", [])) <= {channel["id"] for channel in channels}, f"{item['id']}'s channels are not all channels")
            for moment in ("created", "updated"):
                self.seconds(item[moment], posted=True)
            need(item["created"] <= item["updated"], f"{item['id']} was updated before it was created")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """Its lenient spellings (mcp-go's GetInt and GetBool): a number or a boolean as a text, a fraction cut to a whole
        number, a null as an argument not given; ``payload``, the old name of ``text``; ``blocks`` as JSON, not text."""
        schema = tool["inputSchema"]
        given = {key: value for key, value in arguments.items() if value is not None or key in schema["required"]}
        for key, value in given.items():
            kind = schema["properties"].get(key, {}).get("type")
            if kind == "number" and isinstance(value, str) and number(value) is not None:
                given[key] = number(value)
            elif kind == "number" and isinstance(value, float):
                if not math.isfinite(value):
                    raise ToolError(f"{key} must be a finite number")
                given[key] = int(value)
            elif kind == "boolean" and isinstance(value, str) and value in ("1", "t", "T", "TRUE", "true", "True", "0", "f", "F", "FALSE", "false", "False"):
                given[key] = value in ("1", "t", "T", "TRUE", "true", "True")
        if tool["name"] == "conversations_add_message":
            if isinstance(given.get("payload"), str):
                old = given.pop("payload")
                given["text"] = given.get("text") or old
            if isinstance(given.get("blocks"), list | dict):
                given["blocks"] = json.dumps(given["blocks"], ensure_ascii=False)
        # The description: the schema's default limit is "1d", and 20 for a search. What the server does without one is this.
        if tool["name"] in ("conversations_history", "conversations_replies"):
            given = {"limit": "", **given}
        if tool["name"] == "conversations_search_messages":
            given = {"limit": 100, **given}
        return given

    # ------------------------------------------------------------------------------------------------
    # Times.

    def seconds(self, at: str, posted: bool = False) -> int:
        """A local time of the data in seconds since 1970: a ValueError when it is not before the run's date, whose start
        what calls made (``posted``) may have."""
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", at, re.ASCII):
            raise ValueError(f"{at!r} is not a local time, YYYY-MM-DDTHH:MM:SS")
        moment = datetime.fromisoformat(at).replace(tzinfo=self.now.tzinfo)
        if moment.year < 2002 or moment > self.now or moment == self.now and not posted:
            raise ValueError(f"{at} is not before {self.today}, the run's date")
        return int(moment.timestamp())

    def ts(self, message: dict) -> str:
        """A message's id in its conversation: its time, a posted one's the start of today, in the order they were posted."""
        return f"{self.seconds(message['at'], posted=True)}.000100" if "at" in message else f"{int(self.now.timestamp())}.{message['number']:06d}"

    def read_to(self, conversation: dict) -> str:
        """The ts up to which the person has read, "" when they never opened it."""
        read = conversation.get("last_read", "")
        return read if not read or TS.fullmatch(read) else f"{self.seconds(read)}.000100"

    def day(self, ts: str) -> date:
        return datetime.fromtimestamp(int(ts[:10]), self.now.tzinfo).date()

    # ------------------------------------------------------------------------------------------------
    # Conversations.

    def named(self, conversation: dict) -> str:
        """A conversation's name as the connector lists it."""
        if conversation["type"] == "im":
            return "@" + self.partner(conversation)["name"]
        if conversation["type"] == "mpim":
            return "mpdm-" + "--".join(self.people[user]["name"] for user in conversation["members"]) + "-1"
        return "#" + conversation["name"]

    def partner(self, conversation: dict) -> dict:
        """The other person of a direct message, oneself in the one with oneself."""
        return self.people[next((user for user in conversation["members"] if user != self.state["user"]), self.state["user"])]

    def visible(self, conversation: dict) -> bool:
        return conversation["type"] == "public_channel" or self.state["user"] in conversation["members"]

    def listed(self, mine: bool = False) -> list[dict]:
        """The conversations Slack lists: those the person can see, or is in, that are not archived."""
        return [item for item in self.state["conversations"] if self.visible(item) and not item.get("archived") and (not mine or self.state["user"] in item["members"])]

    def resolved(self, channel: str) -> str:
        """The id for a ``#name`` or an ``@name``, any other text as it is."""
        if channel[:1] not in ("#", "@"):
            return channel
        found = [item["id"] for item in self.listed() if self.named(item) == channel]
        if not found:
            raise ToolError(f"channel {quoted(channel)} not found")
        return found[0]

    def opened(self, channel: str) -> dict:
        """The conversation with this id, which the person can read."""
        found = self.conversations.get(channel)
        if found is None or not self.visible(found):
            raise ToolError("channel_not_found")
        return found

    def channel_row(self, conversation: dict, counted: bool = True) -> dict:
        row = {"ID": conversation["id"], "Name": self.named(conversation)}
        if conversation["type"] == "im":
            return {**row, "Purpose": f"DM with {self.partner(conversation)['real_name']}", "MemberCount": 2}
        if conversation["type"] == "mpim":
            names = " ".join("@" + self.people[user]["name"] for user in conversation["members"])
            return {**row, "Topic": "Group messaging", "Purpose": f"Group messaging with: {names}", "MemberCount": 0}
        return {**row, "Topic": conversation.get("topic", ""), "Purpose": conversation.get("purpose", ""), "MemberCount": len(conversation["members"]) if counted else 0}

    # ------------------------------------------------------------------------------------------------
    # Messages.

    def thread(self, conversation: dict, ts: str) -> tuple[dict, dict] | None:
        """The message with this ts and the one its thread hangs from, itself when it is no reply."""
        return next(((part, message) for message in conversation["messages"] for part in (message, *message.get("replies", [])) if self.ts(part) == ts), None)

    def message_row(self, message: dict, parent: dict, channel: str) -> dict:
        author, files = self.people[message["user"]], message.get("files", [])
        ts = self.ts(message)
        return {
            "MsgID": ts, "UserID": author["id"], "UserName": author["name"], "RealName": author["real_name"], "Channel": channel,
            "ThreadTs": self.ts(parent) if parent.get("replies") else "", "Text": cleaned(stored(message)),
            "Time": f"{datetime.fromtimestamp(int(ts[:10]), UTC):%Y-%m-%dT%H:%M:%SZ}",
            "Reactions": "|".join(f"{emoji}:{len(users)}" for emoji, users in message.get("reactions", {}).items()),
            "BotName": author["real_name"] if author.get("is_bot") else "", "FileCount": len(files),
            "AttachmentIDs": ", ".join(f"{file} ({self.files[file]['name']})" for file in files), "HasMedia": bool(files) or self.pictured(message),
        }

    def pictured(self, message: dict) -> bool:
        return "blocks" in message and any(block["type"] == "image" for block in blocks_of(message["blocks"]))

    def history(self, conversation: dict, oldest: str = "") -> list[tuple[dict, dict]]:
        """A conversation's messages after ``oldest``, newest first, without the replies: each and its thread's first, itself."""
        return [(message, message) for message in sorted(conversation["messages"], key=self.ts, reverse=True) if self.ts(message) > oldest]

    def span(self, limit: str, cursor: str, page: int) -> tuple[int, str, str]:
        """How many messages a ``limit`` asks for, and the ts they are after and before. ``page`` is Slack's own number."""
        if limit[-1:] in ("d", "w", "m") and limit:
            if len(limit) < 2:
                raise ToolError(f"invalid duration limit {quoted(limit)}: too short")
            count = number(limit[:-1])
            if count is None or count <= 0:
                raise ToolError(f"invalid duration limit {quoted(limit)}: must be a positive integer followed by 'd', 'w', or 'm'")
            try:
                if limit[-1] == "m":
                    months = self.today.year * 12 + self.today.month - 1 - count
                    first = date(months // 12, months % 12 + 1, 1) + timedelta(days=self.today.day - 1)
                else:
                    first = self.today - timedelta(days=count * (7 if limit[-1] == "w" else 1) - 1)
                oldest = f"{max(0, int(datetime.combine(first, time(), self.now.tzinfo).timestamp())):010d}.000000"
            except (ValueError, OverflowError):  # Before the first year there is.
                oldest = ""
            return 100, oldest, f"{int(self.now.timestamp()) + 1}.000000"
        # The description: with a cursor a number is not looked at, and Slack gives a page of its own size.
        count = page if cursor else 50 if limit == "" else number(limit)
        if count is None:
            raise ToolError(f"invalid numeric limit: {quoted(limit)}")
        if count < 0:
            raise ToolError("invalid_arguments")
        return min(count, 999) or page, "", ""

    def paged(self, messages: list[tuple[dict, dict]], channel: str, limit: str, cursor: str, activity: bool, page: int, first: dict | None = None) -> str:
        """A page of ``messages``, in their order, with ``first`` whatever the range of days. Its cursor is the ts of the next one, on the last row there is: as in the
        connector, a page of hidden notices alone has none."""
        count, oldest, latest = self.span(limit, cursor, page)
        if cursor:
            places = [encoded("next_ts:" + self.ts(message).replace(".", "")) for message, _ in messages]
            if cursor not in places:
                raise ToolError("invalid_cursor")
            messages = messages[places.index(cursor) :]
        inside = [pair for pair in messages if pair[0] is first or self.ts(pair[0]) > oldest and (not latest or self.ts(pair[0]) < latest)]
        rows = [self.message_row(*pair, channel) for pair in inside[:count] if activity or "subtype" not in pair[0]]
        if rows and count < len(inside):
            rows[-1]["Cursor"] = encoded("next_ts:" + self.ts(inside[count][0]).replace(".", ""))
        return csv(MESSAGE_COLUMNS, rows)

    def conversations_history(self, channel_id: str, limit: str, include_activity_messages: bool, cursor: str = "") -> str:
        if not channel_id:
            raise ToolError("channel_id must be a string")
        found = self.opened(self.resolved(channel_id))
        return self.paged(self.history(found), found["id"], limit, cursor, include_activity_messages, 100)

    def conversations_replies(self, channel_id: str, thread_ts: str, limit: str, include_activity_messages: bool, cursor: str = "") -> str:
        if not channel_id:
            raise ToolError("channel_id must be a string")
        channel = self.resolved(channel_id)
        if not thread_ts:
            raise ToolError("thread_ts must be a string")
        found = self.opened(channel)
        _, parent = self.thread(found, thread_ts) or (None, None)
        if parent is None or "subtype" in parent:
            raise ToolError("thread_not_found")
        replies = sorted(parent.get("replies", []), key=self.ts)
        return self.paged([(part, parent) for part in (parent, *replies)], found["id"], limit, cursor, include_activity_messages, 1000, parent)

    def conversations_add_message(self, channel_id: str, content_type: str, text: str = "", blocks: str = "", thread_ts: str = "") -> str:
        if not channel_id:
            raise ToolError("channel_id must be a string")
        channel = self.resolved(channel_id)
        if thread_ts and "." not in thread_ts:
            raise ToolError("thread_ts must be a valid timestamp in format 1234567890.123456")
        if content_type not in ("text/plain", "text/markdown"):
            raise ToolError("content_type must be either 'text/plain' or 'text/markdown'")
        laid = blocks_of(blocks) if blocks and blocks.strip(BLANKS) not in ("{}", "null") else None
        if not text and laid is None:
            raise ToolError("either text or blocks must be provided")
        found = self.postable(channel)
        text = text[:MOST_POSTED]
        said = {"text": text, **({"format": content_type} if laid is None else {"blocks": blocks} if laid else {})}
        if not text.strip() and not laid:
            raise ToolError("no_text")
        while (made := self.new_number()) <= self.highest:
            pass
        said = {"number": made, "user": self.state["user"], **said}
        if thread_ts:
            _, parent = self.thread(found, thread_ts) or (None, None)
            if parent is None:
                raise ToolError("thread_not_found")
            if "subtype" in parent:
                raise ToolError("cannot_reply_to_message")
            parent.setdefault("replies", []).append(said)
        else:
            found["messages"].append(said)
        return f"Successfully posted message to channel {found['id']}" + (f" in thread {thread_ts}" if thread_ts else "") + f" (ts={self.ts(said)})"

    def postable(self, channel: str) -> dict:
        """The conversation a post to ``channel`` lands in: an id, a channel's name, or a person's id, whose direct message is
        opened when there is none."""
        if channel in self.people:
            members = {self.state["user"], channel}
            if (found := next((item for item in self.state["conversations"] if item["type"] == "im" and set(item["members"]) == members), None)) is None:
                if self.people[channel].get("deleted"):
                    raise ToolError("channel_not_found")
                found = {"id": self.new_id("D", self.conversations), "type": "im", "members": sorted(members), "messages": []}
                self.state["conversations"].append(found)
            return found
        found = self.opened(next((item["id"] for item in self.listed() if item.get("name") == channel), channel))
        if found.get("archived"):
            raise ToolError("is_archived")
        if self.state["user"] not in found["members"]:
            raise ToolError("not_in_channel")
        return found

    def new_id(self, letter: str, taken: dict) -> str:
        while (made := f"{letter}{self.new_number():010d}") in taken:
            pass
        return made

    def reacted(self, channel_id: str, timestamp: str, emoji: str) -> tuple[str, str, dict]:
        """The channel's id, the emoji's name and the message a reaction is for."""
        if not channel_id:
            raise ToolError("channel_id is required")
        channel, emoji = self.resolved(channel_id), emoji.strip(":")
        if not timestamp or not emoji:
            raise ToolError(f"{'emoji' if timestamp else 'timestamp'} is required")
        found = self.opened(channel)
        if found.get("archived"):
            raise ToolError("is_archived")
        if not TS.fullmatch(timestamp):
            raise ToolError("bad_timestamp")
        if (message := self.thread(found, timestamp)) is None:
            raise ToolError("message_not_found")
        if not EMOJI.fullmatch(emoji):
            raise ToolError("invalid_name")
        return channel, emoji, message[0]

    def reactions_add(self, channel_id: str, timestamp: str, emoji: str) -> str:
        channel, emoji, message = self.reacted(channel_id, timestamp, emoji)
        reactions = message.setdefault("reactions", {})
        if self.state["user"] in reactions.get(emoji, []):
            raise ToolError("already_reacted")
        reactions.setdefault(emoji, []).append(self.state["user"])
        return f"Successfully added :{emoji}: reaction to message {timestamp} in channel {channel}"

    def reactions_remove(self, channel_id: str, timestamp: str, emoji: str) -> str:
        channel, emoji, message = self.reacted(channel_id, timestamp, emoji)
        reactions = message.get("reactions", {})
        if self.state["user"] not in reactions.get(emoji, []):
            raise ToolError("no_reaction")
        reactions[emoji].remove(self.state["user"])
        if not reactions[emoji]:
            del reactions[emoji]
        if not reactions:
            del message["reactions"]
        return f"Successfully removed :{emoji}: reaction from message {timestamp} in channel {channel}"

    def attachment_get_data(self, file_id: str) -> str:
        if not file_id:
            raise ToolError("file_id is required")
        shared = {file for item in self.state["conversations"] if self.visible(item) for message in item["messages"] for part in (message, *message.get("replies", [])) for file in part.get("files", [])}
        if file_id not in shared:
            raise ToolError("file_not_found")
        file = self.files[file_id]
        size = len(file["text"].encode() if "text" in file else base64.b64decode(file["base64"]))
        if size > MOST_ATTACHED:
            raise ToolError(f"file size {size} bytes exceeds maximum allowed size of {MOST_ATTACHED} bytes")

        def inside(text: str) -> str:
            for mark, code in (("\\", r"\\"), ('"', r"\""), ("\n", r"\n"), ("\r", r"\r"), ("\t", r"\t")):
                text = text.replace(mark, code)
            return text

        encoding, content = ("none", file["text"]) if "text" in file else ("base64", file["base64"])
        return f'{{"file_id":"{file_id}","filename":"{inside(file["name"])}","mimetype":"{inside(file["mimetype"])}","size":{size},"encoding":"{encoding}","content":"{inside(content)}"}}'

    # ------------------------------------------------------------------------------------------------
    # Search.

    def filter_date(self, name: str, text: str) -> str:
        """A date filter's value as Slack is asked it: a day, or, of ``during``, a month when it names one."""
        lower = text.strip().lower()
        ago = {"today": 0, "yesterday": 1, "tomorrow": -1}.get(lower)
        if ago is None and (found := re.fullmatch(r"(\d{1,9})\s+days?\s+ago", lower, re.ASCII)):
            ago = int(found[1])
        try:
            told = flexible_date(text) if ago is None else (self.today - timedelta(days=ago), False)
        except OverflowError:
            told = None
        if told is None:
            # The description: a month alone, such as "July", is one it gives as an example.
            raise ToolError(f"invalid '{name}' date: unable to parse date: {text.strip()}")
        return told[0].isoformat()[: 7 if told[1] and name == "during" else 10]

    def filter_person(self, raw: str) -> str:
        raw = raw.strip()
        if raw[:1] in ("U", "W") and raw in self.people:
            return f"<@{raw}>"
        if raw[:1] not in ("U", "W"):
            raw = raw.removeprefix("<@").removeprefix("@")
            if found := next((user["id"] for user in self.people.values() if user["name"] == raw), None):
                return f"<@{found}>"
        raise ToolError(f"user {quoted(raw)} not found")

    def filter_channel(self, raw: str) -> str:
        raw = raw.strip()
        if raw[:1] not in ("#", "C", "G"):
            raise ToolError(f"invalid channel format: {quoted(raw)}")
        for item in self.listed():
            if raw == item["id"] or raw[0] == "#" and raw == self.named(item):
                return self.named(item)
        raise ToolError(f"channel {quoted(raw)} not found")

    def conversations_search_messages(
        self, limit: int, cursor: str, search_query: str = "", filter_in_channel: str = "", filter_in_im_or_mpim: str = "", filter_users_with: str = "", filter_users_from: str = "",
        filter_threads_only: bool = False, filter_date_before: str = "", filter_date_after: str = "", filter_date_on: str = "", filter_date_during: str = "",
    ) -> str:
        # The description: a message's address is not looked up; it is searched for as words.
        plain, filters = [], {name: [] for name in FILTERS}
        for token in search_query.split():
            name, colon, value = token.partition(":")
            if colon and name.lower() in FILTERS:
                filters[name.lower()].append(value)
            else:
                plain.append(token)
        if filter_threads_only:
            filters["is"].append("thread")
        if filter_in_channel:
            filters["in"].append(self.filter_channel(filter_in_channel))
        elif filter_in_im_or_mpim:
            # The description: an id of a direct message (D...) is not found; only a person is.
            filters["in"].append(self.filter_person(filter_in_im_or_mpim))
        if filter_users_with:
            filters["with"].append(self.filter_person(filter_users_with))
        if filter_users_from:
            filters["from"].append(self.filter_person(filter_users_from))
        if filter_date_on and (filter_date_during or filter_date_before or filter_date_after):
            raise ToolError("'on' cannot be combined with other date filters")
        if filter_date_during and (filter_date_before or filter_date_after):
            raise ToolError("'during' cannot be combined with 'before' or 'after'")
        dates = {name: self.filter_date(name, text) for name, text in (("on", filter_date_on), ("during", filter_date_during), ("after", filter_date_after), ("before", filter_date_before)) if text}
        if "after" in dates and "before" in dates and dates["after"] > dates["before"]:
            raise ToolError("'after' date is after 'before' date")
        for name, value in dates.items():
            filters[name].append(value)
        page = 1
        if cursor:
            text = decoded(cursor)
            if text is None:
                raise ToolError("invalid cursor: illegal base64 data")
            if text.count(":") != 1:
                raise ToolError(f"invalid cursor: {cursor}")
            page = number(text.partition(":")[2])
            if page is None or page < 1:
                raise ToolError(f"invalid cursor page: {text.partition(':')[2]}")
        if limit < 1:
            raise ToolError("invalid_arguments")
        limit = min(limit, 100)

        found = self.matches(" ".join([*plain, *(f"{name}:{value}" for name in FILTERS for value in dict.fromkeys(filters[name]))]))
        rows = []
        for conversation, message, parent in found[(page - 1) * limit : page * limit]:
            where = self.partner(conversation)["id"] if conversation["type"] == "im" else self.named(conversation).removeprefix("#")
            ts, first = self.ts(message), self.ts(parent)
            reply = message is not parent
            # What Slack's search says of a message has no reactions, files or thread: the thread is read off the permalink.
            rows.append(self.message_row(message, parent, f"{conversation['id']} (#{where})") | {
                "ThreadTs": first if reply else "", "Reactions": "", "BotName": "", "FileCount": 0, "AttachmentIDs": "", "HasMedia": self.pictured(message),
                "Permalink": f"{self.state['workspace']}/archives/{conversation['id']}/p{ts.replace('.', '')}" + (f"?thread_ts={first}&cid={conversation['id']}" if reply else ""),
            })
        if rows and page * limit < len(found):
            rows[-1]["Cursor"] = encoded(f"page:{page + 1}")
        return csv(MESSAGE_COLUMNS, rows)

    def matches(self, query: str) -> list[tuple[dict, dict, dict]]:
        """What Slack finds for a query, newest first: each message, its conversation and its thread's first message."""
        if not query:
            raise ToolError("no_query")
        # Every word must be there and no excluded one; of one modifier's several values, any.
        needed: dict[str, list[Callable]] = {}
        excluded: list[Callable] = []
        for minus, name, value in re.findall(r'(-?)(?:([A-Za-z]+):(?!//))?("[^"]*"|[^\s"]+|")', unescaped(query)):
            if name and name.lower() not in MODIFIERS:
                name, value = "", f"{name}:{value}"
            if not name and value.isascii() and not words(value):  # A mark alone, such as a dash, is no word.
                continue
            test = self.modifier(name.lower(), value.strip('"')) if name else self.word(value)
            if minus:
                excluded.append(test)
            else:
                needed.setdefault(name.lower() or f"word {len(needed)}", []).append(test)
        if not needed and not excluded:
            return []
        found = [
            (conversation, part, message)
            for conversation in self.state["conversations"] if self.visible(conversation)
            for message in conversation["messages"] if "subtype" not in message
            for part in (message, *message.get("replies", []))
        ]
        kept = [item for item in found if all(any(test(*item) for test in tests) for tests in needed.values()) and not any(test(*item) for test in excluded)]
        return sorted(kept, key=lambda item: (self.ts(item[1]), item[0]["id"]), reverse=True)

    def word(self, value: str) -> Callable:
        """A test of a message's text: a word, the words of a "phrase" in a row, or how a word begins (3 letters* or more)."""
        begins = re.fullmatch(r"\w{3,}\*", value) is not None
        sought = words(value)

        def test(conversation: dict, message: dict, parent: dict) -> bool:
            text = unescaped(cleaned(stored(message)))
            told = words(text)
            if begins:
                return any(word.startswith(sought[0]) for word in told)
            if not sought:  # An emoji.
                return value.strip('"') in text
            return any(told[place : place + len(sought)] == sought for place in range(len(told)))

        return test

    def modifier(self, name: str, value: str) -> Callable:
        """A test for ``name:value``: a ToolError when the app does not know it."""
        lower = value.lower()
        if name == "is" and lower in IS:
            return lambda conversation, message, parent: bool(parent.get("replies"))
        if name == "has" and lower in HAS:
            return lambda conversation, message, parent: bool(message.get("files")) if lower == "file" else re.search(r"https?://", stored(message)) is not None
        if name in ("has", "hasmy") and EMOJI.fullmatch(lower.strip(":")) and lower.startswith(":"):
            mine = {self.state["user"]} if name == "hasmy" else set(self.people)
            return lambda conversation, message, parent: bool(mine & set(message.get("reactions", {}).get(lower.strip(":"), [])))
        if name in ("from", "with", "in"):
            people = self.meant(value)
            if name == "from":
                return lambda conversation, message, parent: message["user"] in people
            if name == "with":
                return lambda conversation, message, parent: bool(people & (set(conversation["members"]) if conversation["type"] in ("im", "mpim") else {part["user"] for part in (parent, *parent["replies"])} if parent.get("replies") else set()))
            channel = re.sub(r"^<#(\w+)(\|.*)?>$", r"\1", value).removeprefix("#")
            return lambda conversation, message, parent: channel in (conversation["id"], self.named(conversation).removeprefix("#")) or conversation["type"] == "im" and self.partner(conversation)["id"] in people
        if name in ("before", "after", "on", "during") and (span := self.days(lower)):
            first, last = span
            return {
                "before": lambda conversation, message, parent: self.day(self.ts(message)) < first,
                "after": lambda conversation, message, parent: self.day(self.ts(message)) > last,
            }.get(name, lambda conversation, message, parent: first <= self.day(self.ts(message)) <= last)
        raise ToolError(f"search modifier {quoted(f'{name}:{value}')} is not supported")

    def meant(self, value: str) -> set[str]:
        """The people a search names: me, <@id>, or a username, display name or real name, maybe after @."""
        if value.lower() in ("me", "@me"):
            return {self.state["user"]}
        name = re.sub(r"^<@(\w+)(\|.*)?>$", r"\1", value).removeprefix("@")
        return {user["id"] for user in self.people.values() if name == user["id"] or name.casefold() in (user["name"], user["real_name"].casefold(), user.get("display_name", "").casefold()) and name}

    def days(self, value: str) -> tuple[date, date] | None:
        """The first and the last day a search's date names: a day, a month (the last one that has begun) or a year."""
        if value in ("today", "yesterday"):
            at = self.today - timedelta(days=value == "yesterday")
            return at, at
        try:
            if re.fullmatch(r"\d{4}", value, re.ASCII):
                return date(int(value), 1, 1), date(int(value), 12, 31)
            if value in MONTH:
                value = f"{self.today.year - (MONTH[value] > self.today.month)}-{MONTH[value]:02d}"
            if re.fullmatch(r"\d{4}-\d\d", value, re.ASCII):
                first = date.fromisoformat(f"{value}-01")
                return first, (first + timedelta(days=31)).replace(day=1) - timedelta(days=1)
        except (ValueError, OverflowError):
            return None
        told = flexible_date(value)
        return (told[0], told[0]) if told else None

    # ------------------------------------------------------------------------------------------------
    # What is unread.

    def conversations_unreads(self, include_messages: bool, channel_types: str, max_channels: int, max_messages_per_channel: int, mentions_only: bool, include_muted: bool) -> str:
        # The description: with an OAuth token mentions_only does nothing, and muted channels are always there.
        if max_messages_per_channel < 0:
            raise ToolError("invalid_arguments")
        most, half = max_messages_per_channel or 100, max_channels // 2
        unread, scanned, calls = [], 0, 0
        for kinds, wanted, budget in ((("im",), ("dm",), max_channels), (("mpim",), ("group_dm",), half), (("public_channel", "private_channel"), ("internal", "partner"), half)):
            if channel_types not in ("all", *wanted) or budget <= 0:
                continue
            found, seen = [], 0
            mine = [item for item in self.listed(mine=True) if item["type"] in kinds]
            for page in range(0, max(len(mine), 1), 200):
                if len(found) >= budget or seen >= max(budget * 2, 50):
                    break
                calls += 1
                for item in mine[page : page + 200]:
                    if len(found) >= budget or seen >= max(budget * 2, 50):
                        break
                    seen, calls, read = seen + 1, calls + 1, self.read_to(item)
                    after = self.history(item, read)
                    if kinds == ("im",):
                        count = sum(message["user"] != self.state["user"] for message, _ in after)
                    elif read in ("", "0000000000.000000") and kinds != ("mpim",):
                        continue
                    else:
                        calls, count = calls + 1, len(after[:most])
                    kind = wanted[bool(item.get("external"))] if len(wanted) == 2 else wanted[0]
                    if count and channel_types in ("all", kind):
                        latest = self.ts(self.history(item)[0][0]) if kind == "dm" else ""
                        found.append((item, {"ChannelID": item["id"], "ChannelName": self.named(item), "ChannelType": kind, "UnreadCount": count, "LastRead": read, "Latest": latest}))
            unread, scanned = unread + found, scanned + seen
        unread.sort(key=lambda pair: ("dm", "group_dm", "partner", "internal").index(pair[1]["ChannelType"]))
        muted = "" if include_muted else "Muted channel filtering is unavailable with xoxp tokens; results may include muted channels. "
        note = (
            f"[xoxp token: scanned {scanned} channels ({calls} API calls), found {len(unread)} with unreads. {muted}"
            "Results may be incomplete — increase max_channels for broader coverage, or use xoxc/xoxd browser tokens for complete results.]\n\n"
        )
        if not include_messages:
            return note + csv(UNREAD_COLUMNS, [row for _, row in unread])
        messages = [self.message_row(*pair, row["ChannelName"]) for item, row in unread for pair in self.history(item, row["LastRead"])[:most] if "subtype" not in pair[0]]
        return note + csv(MESSAGE_COLUMNS, messages)

    def conversations_mark(self, channel_id: str, ts: str = "") -> str:
        if not channel_id:
            raise ToolError("channel_id is required")
        channel = self.resolved(channel_id)
        if not ts:
            try:
                newest = self.history(self.opened(channel))
            except ToolError as error:
                raise ToolError(f"failed to get latest message: {error}") from error
            if not newest:
                return "No messages to mark as read"
            ts = self.ts(newest[0][0])
        try:
            found = self.opened(channel)
            if self.state["user"] not in found["members"]:
                raise ToolError("not_in_channel")
            if not TS.fullmatch(ts):
                raise ToolError("invalid_timestamp")
        except ToolError as error:
            raise ToolError(f"failed to mark conversation as read: {error}") from error
        found["last_read"] = ts
        return f"Marked {channel} as read up to {ts}"

    # ------------------------------------------------------------------------------------------------
    # Channels.

    def conversations_join(self, channel_id: str) -> str:
        found = self.membership(channel_id, "join")
        if self.state["user"] not in found["members"]:
            found["members"].append(self.state["user"])
        return f"Successfully joined {found['id']}"

    def conversations_leave(self, channel_id: str) -> str:
        found = self.membership(channel_id, "leave")
        if self.state["user"] not in found["members"]:
            return f"Not a member of {found['id']}"
        if found.get("general") or found["members"] == [self.state["user"]]:
            raise ToolError(f"failed to leave conversation: {'cant_leave_general' if found.get('general') else 'last_member'}")
        found["members"].remove(self.state["user"])
        found.pop("last_read", None)
        return f"Successfully left {found['id']}"

    def membership(self, channel_id: str, action: str) -> dict:
        """The channel to join or leave."""
        if not channel_id:
            raise ToolError("channel_id is required")
        try:
            channel = self.resolved(channel_id)
        except ToolError as error:
            raise ToolError(f"failed to resolve channel: {error}") from error
        try:
            found = self.opened(channel)
            if found["type"] in ("im", "mpim"):
                raise ToolError("method_not_supported_for_channel_type")
            if found.get("archived"):
                raise ToolError("is_archived")
        except ToolError as error:
            raise ToolError(f"failed to {action} conversation: {error}") from error
        return found

    @staticmethod
    def types(text: str) -> list[str]:
        """The types a comma-separated text names, both kinds of channel when it names none."""
        return [kind for kind in TYPES if kind in map(str.strip, text.split(","))] or ["public_channel", "private_channel"]

    def channels_list(self, channel_types: str, limit: int, query_targets: str, query: str = "", sort: str = "popularity", cursor: str = "") -> str:
        kinds, limit = self.types(channel_types), min(limit or 100, 999)
        rows = sorted((self.channel_row(item) for item in self.listed() if item["type"] in kinds), key=lambda row: row["ID"])
        if query:
            targets = [part.strip().lower() for part in query_targets.split(",")]
            columns = [column for column in ("Name", "Topic", "Purpose") if column.lower() in targets] or ["Name"]
            rows = [row for row in rows if any(query.lower() in row.get(column, "").lower() for column in columns)]
        # A cursor that is not one, or is past the end, starts again from the first.
        last = decoded(cursor) if cursor else None
        start = 0 if last is None else next((place for place, row in enumerate(rows) if row["ID"] > last), 0)
        if start + limit < start:
            raise panic("channels_list", start, start + limit)
        page = rows[start : start + limit]
        after = encoded(page[-1]["ID"]) if start + limit < len(rows) else ""
        if sort == "popularity":
            page.sort(key=lambda row: -row["MemberCount"])
        if page:
            page[-1]["Cursor"] = after
        return csv(CHANNEL_COLUMNS, page)

    def channels_me(self, limit: int, channel_types: str = "", cursor: str = "") -> str:
        kinds, limit = self.types(channel_types), min(limit or 100, 999)
        rows = [self.channel_row(item, counted=False) for item in self.listed(mine=True) if item["type"] in kinds]
        start = 0
        if cursor:
            following = [f"team:{row['ID']}" for row in rows]
            if (told := decoded(cursor)) not in following:
                raise ToolError("failed to fetch your channels: invalid_cursor")
            start = following.index(told)
        if limit < 0:
            raise panic("channels_me", 0, limit)
        # It asks Slack for 200 at a time, and its cursor is Slack's: those of a page past the limit are lost.
        end = start + 200 * math.ceil(limit / 200)
        page = rows[start : start + limit]
        if page and end < len(rows):
            page[-1]["Cursor"] = encoded(f"team:{rows[end]['ID']}")
        return csv(CHANNEL_COLUMNS, page)

    # ------------------------------------------------------------------------------------------------
    # People and user groups.

    def users_search(self, query: str, limit: int) -> str:
        query = query.strip()
        if not query:
            raise ToolError("query is required")
        limit = min(limit, 100) if limit > 0 else 10
        people = [user for user in self.people.values() if not user.get("deleted")]
        if re.fullmatch(r"[UW][A-Z0-9]{2,}", query, re.ASCII):
            if query not in self.people:
                raise ToolError("users search failed: user_not_found")
            found = [user for user in people if user["id"] == query]
        else:
            found = [user for user in people if any(query.lower() in user.get(key, "").lower() for key in ("name", "real_name", "display_name", "email"))][:limit]
        if not found:
            return "No users found matching the query."
        direct = {self.partner(item)["id"]: item["id"] for item in self.state["conversations"] if item["type"] == "im"}
        return csv(USER_COLUMNS, [
            {"UserID": user["id"], "UserName": user["name"], "RealName": user["real_name"], "DisplayName": user.get("display_name", ""), "Email": user["email"], "Title": user.get("title", ""), "DMChannelID": direct.get(user["id"], "")}
            for user in found
        ])

    def group_row(self, group: dict, counted: bool = True) -> dict:
        def moment(at: str) -> str:
            return f"{datetime.fromtimestamp(self.seconds(at, posted=True), UTC):%Y-%m-%dT%H:%M:%SZ}"

        return {
            "id": group["id"], "name": group["name"], "handle": group["handle"], "description": group.get("description", ""), "user_count": len(group["users"]) if counted else 0,
            "is_external": group.get("external", False), "date_create": moment(group["created"]), "date_update": moment(group["updated"]),
        }

    def usergroups_list(self, include_users: bool, include_count: bool, include_disabled: bool) -> str:
        # The description: include_users shows nobody; its table has no column for them.
        return csv(GROUP_COLUMNS, [self.group_row(group, include_count) for group in self.groups.values() if include_disabled or not group.get("disabled")])

    def usergroups_me(self, action: str, usergroup_id: str = "") -> str:
        me = self.state["user"]
        if action not in ("list", "join", "leave"):
            raise ToolError("action must be 'list', 'join', or 'leave'")
        if action == "list":
            return csv(GROUP_COLUMNS, [self.group_row(group) for group in self.groups.values() if me in group["users"] and not group.get("disabled")])
        if not usergroup_id:
            raise ToolError("usergroup_id is required for join/leave actions")
        members = self.group(usergroup_id)["users"]
        if (me in members) == (action == "join"):
            return f"You are {'already' if action == 'join' else 'not'} a member of this user group."
        group = self.staffed(usergroup_id, [*members, me] if action == "join" else [user for user in members if user != me])
        said = "Successfully joined the user group." if action == "join" else "Successfully left the user group."
        return dumped({"message": said, "group_id": group["id"], "group_name": group["name"], "user_count": len(group["users"])})

    def group(self, usergroup_id: str) -> dict:
        if usergroup_id not in self.groups:
            raise ToolError("no_such_subteam")
        return self.groups[usergroup_id]

    def staffed(self, usergroup_id: str, users: list[str]) -> dict:
        """The group, with ``users`` its members instead of those it had."""
        group = self.group(usergroup_id)
        if not users:
            raise ToolError("no_users_provided")
        if not set(users) <= set(self.people) or any(self.people[user].get("deleted") for user in users):
            raise ToolError("invalid_users")
        if any(self.people[user].get("is_bot") for user in users):
            raise ToolError("invalid_user")
        group.update(users=list(dict.fromkeys(users)), updated=f"{self.today}T00:00:00")
        return group

    def usergroups_users_update(self, usergroup_id: str, users: str) -> str:
        if not usergroup_id or not users:
            raise ToolError(f"{'users' if usergroup_id else 'usergroup_id'} is required")
        group = self.staffed(usergroup_id, listed_ids(users))
        return dumped({**self.group_row(group), "users": ",".join(group["users"])})

    def described(self, group: dict, name: str, handle: str, description: str, channels: str) -> str:
        """Give a group what is not empty of these, and answer as the connector does."""
        others = [item for item in self.groups.values() if item is not group]
        if name and any(item["name"] == name for item in others):
            raise ToolError("name_already_exists")
        if handle and not HANDLE.fullmatch(handle):
            raise ToolError("bad_handle")
        if handle and handle in {*(item["handle"] for item in others), *(user["name"] for user in self.people.values()), *(item.get("name") for item in self.state["conversations"])}:
            raise ToolError("handle_already_exists")
        linked = listed_ids(channels)
        if any(channel not in self.conversations or not self.visible(self.conversations[channel]) or "name" not in self.conversations[channel] for channel in linked):
            raise ToolError("invalid_channel_provided")
        group.update({key: value for key, value in (("name", name), ("handle", handle), ("description", description), ("channels", linked)) if value}, updated=f"{self.today}T00:00:00")
        return dumped(self.group_row(group))

    def usergroups_create(self, name: str, handle: str = "", description: str = "", channels: str = "") -> str:
        if not name:
            raise ToolError("name is required")
        if not name.strip():
            raise ToolError("missing_subteam_name")
        handle = handle or re.sub(r"[^a-z0-9._]+", "-", name.lower()).strip("-")
        if not handle:
            raise ToolError("bad_handle")
        group = {"id": self.new_id("S", self.groups), "users": [], "created": f"{self.today}T00:00:00"}
        made = self.described(group, name, handle, description, channels)
        self.state.setdefault("usergroups", []).append(group)
        return made

    def usergroups_update(self, usergroup_id: str, name: str = "", handle: str = "", description: str = "", channels: str = "") -> str:
        if not usergroup_id:
            raise ToolError("usergroup_id is required")
        if not (name or handle or description or channels):
            raise ToolError("at least one update field (name, handle, description, or channels) is required")
        return self.described(self.group(usergroup_id), name, handle, description, channels)


def listed_ids(text: str) -> list[str]:
    """The parts of a comma-separated text, without the empty ones."""
    return list(filter(None, map(str.strip, text.split(","))))
