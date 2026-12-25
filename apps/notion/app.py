"""Notion, through Notion's own open-source connector.

The tools, their schemas (connector.json, its tools/list) and their errors are those of
https://github.com/makenotion/notion-mcp-server at v2.7.0 (commit 9508ae7; MIT, see LICENSE). It passes each call on to
Notion's API and answers with the API's JSON as one text, errors too, which it does not mark as errors
(src/openapi-mcp-server/mcp/proxy.ts, client/http-client.ts). In one thing this app departs from it: see API_create_a_comment.

What Notion does follows its documentation for the version the connector asks for, 2025-09-03 (2026-03-11 for the two
markdown tools), under https://developers.notion.com/:

  * reference/post-search, search-optimizations-and-limitations: a search compares titles only, a database's own and not
    its data source's (guides/get-started/upgrade-guide-2025-09-03);
  * reference/filter-data-source-entries, sort-data-source-entries, pagination, request-limits, status-codes;
  * reference/page-property-values, property-object, update-data-source-properties, property-item-object: a table's columns
    and rows; reference/post-page, patch-page, trash-page, move-page: pages;
  * reference/block, patch-block-children, update-a-block, delete-a-block: a page's content;
  * reference/comment-object, create-a-comment, guides/data-apis/working-with-comments: only open comments are listed;
  * reference/update-page-markdown, guides/data-apis/enhanced-markdown: the markdown, in its version 1.

Two answers come from users' reports, not the documentation: the refusals of content under ``type`` in API-update-a-block
(the repository's issue 271) and of a page as the parent in API-create-a-data-source (issue 218).

Where Notion documents nothing, the choice made here is this:

  * a search finds titles with every word of the query in them, whatever its case and accents; the punctuation around a
    word, the commas in a number and the kind of apostrophe do not count;
  * blocks stand at most 50 levels deep;
  * what a write in markdown cannot keep here is refused, by name: an unknown tag, attribute, color or code language, and
    the colors of table cells, media and references. A table's fit-page-width is let go;
  * rows come in the data's order, new ones last; a sort puts empty values last, options in their list's order;
  * a text filter ignores case; a date filter looks at a range's start; a date is UTC's; past_week and next_week are the 7
    days up to and from today, this_week is Sunday to Saturday;
  * now is the start of the run's date for all that a run does; of two edits in a run, the later counts as newer;
  * nothing under something in the trash is found or edited;
  * an edit as markdown keeps the blocks whose own markdown it leaves as it is. The others it matches by type and order,
    not content: without its second row, a table's third row takes the second's place and id;
  * it keeps a code block's caption, a file's name and a column's width, which markdown does not show, and refuses to
    change the text of a code block that has styles;
  * insert_content with after puts the content after the innermost block the selection ends in and all that block holds;
  * a column that changes from one type with options to another keeps its options and values unless given others, and
    one that changes otherwise keeps the values that read as the new type, a text that is a number say, and no others;
  * the words of the errors, but for those documented.

Not modelled, and refused: formula, rollup, place, button and verification columns, files Notion hosts, templates, synced
and custom blocks, meeting notes, and the API's body fields named nowhere below.

The data file: ``workspace`` {id, name}; ``bot`` {id, name}, the connection itself; ``users`` [{id, name, email}];
``databases``, ``pages`` and ``comments``. All of it is shared with the connection. Every id is a UUID with dashes, every
time like 2026-05-01T09:00:00.000Z. What is made has ``created``, ``edited`` and ``by``, a user's id, and maybe
``editor``, who edited it last, and ``trashed``.

  * A database has ``id``, ``title``, and ``data_sources`` [{id, name, properties, maybe description}], and maybe
    ``icon``, ``cover``, ``inline`` and ``description``. ``properties`` is {column name: {id, type}}, with ``options``
    [{id, name, maybe color and description, and a status's group}] for select, multi_select and status, a status's
    ``default``, a number's ``format``, a unique_id's ``prefix``, and a relation's ``data_source``, the id of the one it points
    to, with ``synced``, the id of that one's column, when the relation is two-way.
  * A page has ``id``, ``parent`` and ``blocks``, and maybe ``icon`` and ``cover`` (an emoji or a web address) and
    ``locked``. ``parent`` is "workspace", the id of the page it is in, or of the data source whose row it is. A row has
    ``properties`` {column name: value}, any other page ``title``. A value is a text; a number; true or false; an option's
    name or a list of them; {start, maybe end and time_zone}; a list of users' or pages' ids; or [{name, url}] for files.
    An empty one is left out. Times and authors of rows are not among them.
  * A block has ``id``, ``type``, the fields of BLOCKS, maybe ``children``, and maybe its own ``created``, ``edited`` and
    ``by``, else its page's. A page or a database inside a page is there as {id, type: child_page or child_database}.
  * A comment has ``id``, ``discussion``, the id its thread shares, ``on``, a page's or block's id, ``text``, ``by``,
    ``created`` and maybe ``resolved``.
  * An option's color is default or a plain one, no background. Nothing is edited after the run's date starts, though
    just then is allowed, as it is when the run's own edits are. A block is no older than its page, nor edited after it.
  * A text is a plain string or, where it has more, a list of {text, maybe link}, {mention: {user, page or database: id}},
    {mention: {date}} and {equation}, each maybe with bold, italic, strikethrough, underline, code and color.
"""

import calendar
import difflib
import functools
import hashlib
import inspect
import json
import math
import re
import unicodedata
import uuid
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any, NamedTuple
from urllib.parse import quote, unquote
from zoneinfo import ZoneInfo, available_timezones

from apps import App, ToolError, problem

HUES = ("gray", "brown", "orange", "yellow", "green", "blue", "purple", "pink", "red")
OPTION_COLORS = {"default", *HUES}
COLORS = {"default", *HUES, *(f"{hue}_background" for hue in HUES)}
MARKS = ("bold", "italic", "strikethrough", "underline", "code")
GROUPS = {"To-do": "gray", "In progress": "blue", "Complete": "green"}
# property-object: a column's types, all but those not modelled; the ones Notion fills in; those whose value is a list.
COLUMNS = {
    "title", "rich_text", "number", "select", "multi_select", "status", "date", "people", "files", "checkbox", "url", "email", "phone_number", "relation",
    "unique_id", "created_time", "created_by", "last_edited_time", "last_edited_by",
}
FILLED = {"unique_id", "created_time", "created_by", "last_edited_time", "last_edited_by"}
CHOICES = {"select", "multi_select", "status"}
NUMBERS = set("""number number_with_commas percent dollar australian_dollar canadian_dollar singapore_dollar euro pound yen ruble rupee won yuan real lira rupiah franc
hong_kong_dollar new_zealand_dollar krona norwegian_krone mexican_peso rand new_taiwan_dollar danish_krone zloty baht forint koruna shekel chilean_peso philippine_peso
dirham colombian_peso riyal ringgit leu argentine_peso uruguayan_peso peruvian_sol""".split())
LANGUAGES = {name.replace("_", " ") for name in """abap arduino bash basic c clojure coffeescript c++ c# css dart diff docker elixir elm erlang flow fortran f# gherkin glsl
go graphql groovy haskell html java javascript json julia kotlin latex less lisp livescript lua makefile markdown markup matlab mermaid nix objective-c ocaml pascal perl
php plain_text powershell prolog protobuf python r reason ruby rust sass scala scheme scss shell sql swift typescript vb.net verilog vhdl visual_basic webassembly xml
yaml java/c/c++/c#""".split()}
# The fields a block has beside its id, type, children and times, by the names of the data file, and what each holds.
# ``text`` is the API's rich_text and a file's ``url`` its external.url.
STYLED = {"text": "text", "color": "color"}
FILE = {"caption": "text", "url": "file"}
BLOCKS: dict[str, dict[str, str]] = {
    **dict.fromkeys(("paragraph", "bulleted_list_item", "numbered_list_item", "toggle", "quote"), STYLED),
    **{f"heading_{level}": {**STYLED, "is_toggleable": "boolean"} for level in (1, 2, 3, 4)},
    "to_do": {"text": "text", "checked": "boolean", "color": "color"},
    "callout": {"text": "text", "icon": "icon", "color": "color"},
    "code": {"caption": "text", "text": "text", "language": "language"},
    "equation": {"expression": "string"},
    "bookmark": {"caption": "text", "url": "url"},
    "embed": {"caption": "text", "url": "url"},
    "link_preview": {"url": "url"},
    **dict.fromkeys(("image", "video", "audio", "pdf"), FILE),
    "file": {**FILE, "name": "string"},
    "table": {"table_width": "width", "has_column_header": "boolean", "has_row_header": "boolean"},
    "table_row": {"cells": "cells"},
    "column_list": {},
    "column": {"width_ratio": "ratio"},
    "divider": {},
    "breadcrumb": {},
    "table_of_contents": {"color": "color"},
}
EMPTY = {"text": "", "color": "default", "boolean": False, "icon": None, "string": None, "ratio": None}
# The fields a new block may leave out.
OPTIONAL = {"color", "is_toggleable", "checked", "icon", "caption", "name", "has_column_header", "has_row_header", "width_ratio"}
# A page or a database where it stands in a page's content.
STUBS = {"child_page", "child_database"}
HOLDERS = {"paragraph", "bulleted_list_item", "numbered_list_item", "toggle", "quote", "to_do", "callout", "table", "column_list", "column"}
# What the markdown has no form for (guides/data-apis/working-with-markdown-content, "Unsupported block types").
UNKNOWN = {"bookmark", "embed", "link_preview", "breadcrumb"}
# Request limits.
MOST_ITEMS, MOST_CHARACTERS, MOST_BLOCKS = 100, 2000, 1000
ZONES = available_timezones()
# What a block has that its markdown does not show, and an edit as markdown keeps.
HIDDEN = {"code": "caption", "file": "name", "column": "width_ratio"}
# How many levels of blocks a page holds: Notion documents no limit, but a run must not end on Python's own.
DEEPEST = 50

TEXT, BOOLEAN = {"type": "string"}, {"type": "boolean"}
RICH = {"anyOf": [TEXT, {"type": "array", "items": {"type": "object"}}]}


def closed(properties: dict, *optional: str) -> dict:
    return {"type": "object", "properties": properties, "required": [key for key in properties if key not in optional], "additionalProperties": False}


def many(item: dict) -> dict:
    return {"type": "array", "items": item}


MADE = {"created": TEXT, "edited": TEXT, "by": TEXT, "editor": TEXT, "trashed": BOOLEAN}
COLUMN = {
    "id": TEXT, "type": TEXT, "description": TEXT, "format": TEXT, "prefix": TEXT, "default": TEXT, "data_source": TEXT, "synced": TEXT,
    "options": many(closed({"id": TEXT, "name": TEXT, "color": TEXT, "description": TEXT, "group": TEXT}, "color", "description", "group")),
}
# What else a column may have depends on its type: check_columns.
COLUMNS_OF = {"type": "object", "additionalProperties": {"type": "object", "properties": COLUMN, "required": ["id", "type"]}}
SOURCE = closed({"id": TEXT, "name": RICH, "description": RICH, "properties": COLUMNS_OF}, "description")
DATA = closed({
    "workspace": closed({"id": TEXT, "name": TEXT}),
    "bot": closed({"id": TEXT, "name": TEXT}),
    "users": many(closed({"id": TEXT, "name": TEXT, "email": TEXT})),
    "databases": many(closed(
        {"id": TEXT, "title": RICH, "description": RICH, "icon": TEXT, "cover": TEXT, "inline": BOOLEAN, "data_sources": many(SOURCE), **MADE},
        "description", "icon", "cover", "inline", "editor", "trashed",
    )),
    "pages": many(closed(
        {"id": TEXT, "parent": TEXT, "title": RICH, "properties": {"type": "object"}, "icon": TEXT, "cover": TEXT, "locked": BOOLEAN, "blocks": many({"type": "object"}), **MADE},
        "title", "properties", "icon", "cover", "locked", "editor", "trashed",
    )),
    "comments": many(closed({"id": TEXT, "discussion": TEXT, "on": TEXT, "text": RICH, "by": TEXT, "created": TEXT, "resolved": BOOLEAN}, "resolved")),
})

UUID = re.compile(r"([0-9a-f]{8})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{12})", re.I)
DATE = re.compile(r"\d{4}-\d\d-\d\d(T\d\d:\d\d(:\d\d(\.\d{1,9})?)?(Z|[+-]\d\d:?\d\d)?)?", re.ASCII)
TIME = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z", re.ASCII)


class Missing:
    """An argument left out, or a value that is not there: JavaScript's undefined."""


MISSING = Missing()


class Place(NamedTuple):
    """Where a page, a database or a block is: ``up`` is the id of what holds it, None at the top of the workspace, and
    ``siblings`` the blocks it stands among, None for a row and at the top."""

    kind: str
    item: dict
    siblings: list | None
    up: str | None
    # The page whose content it is in: itself for a page, None for a database.
    page: dict | None


class Item(NamedTuple):
    """A block as markdown says it: its own markdown, its fields, its children, or the id of the block it stands for."""

    source: str
    block: dict
    children: list["Item"]
    refers: str | None = None


def failure(message: str, code: str = "validation_error", status: int = 400) -> ToolError:
    """An error of Notion's API, which the connector gives as an ordinary answer."""
    return ToolError(compact({"status": status, "object": "error", "code": code, "message": message}), flagged=False)


def compact(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def unfit(path: str, expected: str, value: Any = MISSING) -> ToolError:
    """What the API says of a request that is not of the form it takes."""
    was = "undefined" if value is MISSING else compact(value)
    return failure(f"{path.split('.')[0].split('[')[0]} failed validation: {path} should be {expected}, instead was `{was if len(was) < 300 else was[:300] + '...'}`.")


def not_json(constant: str) -> None:
    raise ValueError(f"{constant} is Python's, not JSON's")


def decoded(value: Any) -> Any:
    """proxy.ts, deserializeValue: a text that is a JSON object or list, up to three times over, is what it says."""
    if isinstance(value, list):
        return [decoded(item) for item in value]
    if isinstance(value, dict):
        return {key: decoded(item) for key, item in value.items()}
    current = value
    for _ in range(3):
        if not isinstance(current, str) or current.strip()[:1] + current.strip()[-1:] not in ("{}", "[]", '""'):
            break
        try:
            current = json.loads(current, parse_constant=not_json)
        except ValueError:
            break
        if isinstance(current, dict | list):
            return decoded(current)
    return value


def tool(where: str, path: str | None = None):
    """A tool, whose arguments the connector passes on as they are: ``path``, an id, in the address, and the others in
    ``where``, the query or the body, which Notion validates."""

    def wrap(function):
        known = {name: known for name, known in inspect.signature(function).parameters.items() if name != "self"}
        # Only API-update-a-block's body has fields named by what it changes: {paragraph: {...}}.
        kinds = {*BLOCKS, *STUBS} if known.pop("content", None) else set()

        @functools.wraps(function, assigned=("__doc__",))
        def act(self, arguments: dict) -> str:
            try:
                given = decoded(arguments)
                if found := problem({}, given, "body", {}):
                    raise failure(f"{where} failed validation: {found}")
                if where == "query":
                    given = {name: value for name, value in given.items() if value is not None}
                for name, parameter in known.items():
                    if name not in given and parameter.default is parameter.empty:
                        raise unfit(f"{'path' if name == path else where}.{name}", "defined")
                for name in given:
                    if name not in known and name not in kinds:
                        raise unfit(f"{where}.{name}", "not present", given[name])
                if path in known and path != "property_id":
                    given[path] = uuid_of(given[path], f"path.{path}")
                return compact(function(self, **given))
            except RecursionError as error:
                raise failure(f"{where} failed validation: {where} is nested too deeply.") from error

        del act.__wrapped__
        return act

    return wrap


def uuid_of(value: Any, path: str) -> str:
    if not isinstance(value, str) or not (parts := UUID.fullmatch(value)):
        raise unfit(path, "a valid uuid", value)
    return "-".join(parts.groups()).lower()


def id_in(url: str) -> str | None:
    """The id at the end of a Notion address (.../p/Title-<32 digits>, user://<id>)."""
    found = re.search(rf"({UUID.pattern})/?$", url, re.I)
    return "-".join(found.groups()[1:]).lower() if found else None


def expect(value: Any, kind: type | tuple, path: str, expected: str) -> Any:
    if not isinstance(value, kind) or (isinstance(value, bool) and kind is not bool):
        raise unfit(path, expected, value)
    return value


def an_object(value: Any, path: str, allowed: set[str] | None = None) -> dict:
    expect(value, dict, path, "an object")
    if allowed is not None and (extra := next((key for key in value if key not in allowed), None)) is not None:
        raise unfit(f"{path}.{extra}", "not present", value[extra])
    return value


def a_list(value: Any, path: str, most: int = MOST_ITEMS) -> list:
    if len(expect(value, list, path, "an array")) > most:
        raise unfit(f"{path}.length", f"≤ `{most}`", len(value))
    return value


def a_text(value: Any, path: str, most: int = MOST_CHARACTERS) -> str:
    if not expect(value, str, path, "a string"):
        raise unfit(path, "populated", value)
    if len(value) > most:
        raise unfit(f"{path}.length", f"≤ `{most}`", len(value))
    return value


def is_url(text: Any, link: bool = False) -> bool:
    """Whether it is a web address or, for a text's ``link``, one to write or call to."""
    return isinstance(text, str) and bool(re.fullmatch(r"https?://[^\s/]\S*" + (r"|(?:mailto|tel):\S+" if link else ""), text))


def a_url(value: Any, path: str, link: bool = False) -> str:
    if not is_url(a_text(value, path), link):
        raise unfit(path, "a valid url", value)
    return value


def one_of(value: Any, choices: Any, path: str) -> str:
    if not isinstance(value, str) or value not in choices:
        raise unfit(path, " or ".join(f"`{json.dumps(choice, ensure_ascii=False)}`" for choice in sorted(choices)), value)
    return value


def is_finite(number: int | float) -> bool:
    """Whether it is a number as JavaScript has them: a whole number can be too large to be one."""
    try:
        return math.isfinite(number)
    except OverflowError:
        return False


def number_of(value: Any, path: str) -> int | float:
    if not is_finite(expect(value, (int, float), path, "a number")):
        raise unfit(path, "a finite number", str(value))
    return value


def is_emoji(text: str) -> bool:
    return 0 < len(text) <= 16 and not re.search(r"[\w\s]", re.sub(r"^[0-9#*](?=\ufe0f?\u20e3)", "", text)) and any(ord(sign) > 0xA8 for sign in text)


def read_icon(value: Any, path: str) -> str:
    """An icon as the API takes it, an emoji or a file, as the data file has it."""
    an_object(value, path, {"type", "emoji", "external"})
    kind = "external" if "external" in value else "emoji"
    if value.get("type", kind) != kind or kind not in value:
        raise unfit(f"{path}.{kind}", "defined", value.get(kind, MISSING))
    if kind == "external":
        return a_url(an_object(value["external"], f"{path}.external", {"url"}).get("url", MISSING), f"{path}.external.url")
    if not is_emoji(expect(value["emoji"], str, f"{path}.emoji", "a string")):
        raise unfit(f"{path}.emoji", "a valid emoji", value["emoji"])
    return value["emoji"]


def show_icon(icon: str | None) -> dict | None:
    return None if icon is None else {"type": "emoji", "emoji": icon} if is_emoji(icon) else {"type": "external", "external": {"url": icon}}


def moment(text: str, zone: str | None = None) -> datetime:
    """A date or a time; UTC when it names no offset and ``zone`` is not given."""
    at = datetime.fromisoformat(text)
    return (at if at.tzinfo else at.replace(tzinfo=ZoneInfo(zone) if zone else UTC)).astimezone(UTC)


def is_date(text: Any) -> bool:
    try:
        return isinstance(text, str) and bool(DATE.fullmatch(text)) and bool(moment(text))
    except (ValueError, OverflowError):
        return False


def date_fault(value: dict) -> str | None:
    """What is wrong with a date {start, end, time_zone}, as the path of the field and what it should be."""
    if not is_date(value.get("start")):
        return "start should be a valid ISO 8601 date string"
    end, zone = value.get("end"), value.get("time_zone")
    if end is not None and not is_date(end):
        return "end should be a valid ISO 8601 date string"
    texts = [text for text in (value["start"], end) if text is not None]
    if zone is not None and (not isinstance(zone, str) or zone not in ZONES):
        return "time_zone should be a valid IANA time zone"
    if zone is not None and any(len(text) == 10 or re.search(r"T.*(Z|[+-])", text) for text in texts):
        return "start and end should have a time and no UTC offset when time_zone is given"
    if end is not None and (len(end) == 10) != (len(value["start"]) == 10):
        return "start and end should both have a time, or neither"
    try:
        if end is not None and moment(end, zone) < moment(value["start"], zone):
            return "end should not be before start"
        moment(value["start"], zone)
    except OverflowError:
        return "start should be a valid ISO 8601 date string"
    return None


def read_date(value: Any, path: str) -> dict:
    an_object(value, path, {"start", "end", "time_zone"})
    if fault := date_fault(value):
        raise failure(f"body failed validation: {path}.{fault}, instead was `{compact(value)}`.")
    return {key: value[key] for key in ("start", "end", "time_zone") if value.get(key) is not None}


def show_date(value: dict | None) -> dict | None:
    return value and {"start": value["start"], "end": value.get("end"), "time_zone": value.get("time_zone")}


def months_away(day: date, count: int) -> date:
    """The day ``count`` months away, or the month's last when it has no such day."""
    year, month = divmod(day.year * 12 + day.month - 1 + count, 12)
    return date(year, month + 1, min(day.day, calendar.monthrange(year, month + 1)[1]))


def folded(text: str) -> str:
    """A text without its case and accents."""
    return "".join(sign for sign in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(sign))


def searchable(text: str) -> str:
    return re.sub(r"(?<=\d),(?=\d{3})", "", folded(text).replace("\u2019", "'"))


def too_deep() -> ToolError:
    return failure(f"Blocks can be nested at most {DEEPEST} levels deep.")


def parts(text: str | list) -> list[dict]:
    return text if isinstance(text, list) else [{"text": text}] if text else []


def style(part: dict) -> dict:
    return {key: part[key] for key in (*MARKS, "color", "link") if key in part}


def tidy(found: list[dict]) -> str | list:
    """Parts as the data file has them: neighbours of one style together, and a plain text as itself."""
    merged: list[dict] = []
    for part in found:
        if part.get("text") == "":
            continue
        if merged and "text" in part and "text" in merged[-1] and style(part) == style(merged[-1]):
            merged[-1] = {**merged[-1], "text": merged[-1]["text"] + part["text"]}
        else:
            merged.append(part)
    return "" if not merged else merged[0]["text"] if len(merged) == 1 and set(merged[0]) == {"text"} else merged


def option_named(column: dict, name: Any) -> dict | None:
    """Names are unique whatever their case (property-object, "Select options")."""
    return next((option for option in column.get("options", []) if isinstance(name, str) and option["name"].casefold() == name.strip().casefold()), None)


def can_hold(block: dict) -> bool:
    return block["type"] in HOLDERS or bool(block.get("is_toggleable"))


def misplaced(holder: str | None, kind: str) -> bool:
    """Whether a block of type ``kind`` cannot stand in one of type ``holder``, None for a page."""
    return (holder == "table") != (kind == "table_row") or (holder == "column_list") != (kind == "column")


def escaped(text: str) -> str:
    return re.sub(r"\r\n?|\n", "<br>", re.sub(r"[\\*~`$\[\]<>{}|^]", r"\\\g<0>", text))


def attributes(text: str, *allowed: str) -> dict[str, str]:
    """The attributes in a tag or a line's end, which should be of those ``allowed``."""
    found = dict(re.findall(r'([\w-]+)="([^"]*)"', text))
    if extra := next((name for name in found if name not in allowed), None):
        raise failure(f'The markdown has an attribute that cannot be kept here: {extra}="{found[extra]}"')
    return found


ATTRIBUTES = r'((?:\s+[\w-]+="[^"]*")*)\s*'
CODE_SPAN = re.compile(r"`((?:[^`\\]|\\.)+)`", re.S)
EQUATION = re.compile(r"\$(?=\S)((?:\\\$|[^$])+?)(?<=\S)\$(?!\d)")
# What holds no marks, whatever it looks like, and the address of a link.
OPAQUE = r"\\.|`(?:[^`\\]|\\.)+`|\$(?=\S)(?:\\\$|[^$])+?(?<=\S)\$(?!\d)"
TARGET = re.compile(r"\]\(((?:[^()\s]|\([^()\s]*\))+)\)")
SPAN = re.compile(rf"<span{ATTRIBUTES}>")
MENTION = re.compile(rf"<mention-(user|page|database|date){ATTRIBUTES}(?:/>|>(.*?)</mention-\1>)")
TAG = re.compile(r"</?[a-z][\w-]*(?=[\s/>])[^>]*>")
# A line that is not a paragraph, whatever its text.
LINE_START = re.compile(r"(?:!\[|[-*+](?= |$)|#{1,6}(?= |$)|>(?= |$)|---\s*$|\||\s)")
NUMBERED = re.compile(r"(\d{1,9})\.(?: (.*))?$")
SUFFIX = re.compile(r'(?<!\\)\s?\{((?:\s*[\w-]+="[^"]*")+)\s*\}\s*$')
MEDIA = re.compile(rf"<(audio|video|file|pdf){ATTRIBUTES}>(.*)</\1>\s*$")
REFERENCE = re.compile(rf"<(page|database|unknown){ATTRIBUTES}(?:/>|>(.*)</\1>)\s*$")


def color_of(name: str | None) -> dict:
    color = (name or "default").replace("_bg", "_background")
    if color not in COLORS:
        raise failure(f"The markdown has a color that does not exist: {name}")
    return {"color": color} if color != "default" else {}


def deeper(line: str) -> bool:
    return line.startswith(("\t", "  "))


def shallower(lines: list[str]) -> list[str]:
    """Nested lines, one level up: without a tab each or, where spaces nest, as many as the first of them has."""
    first = next((line for line in lines if line.strip()), "")
    spaces = len(first) - len(first.lstrip(" ")) or 4
    return [line[1:] if line.startswith("\t") else re.sub(rf"^ {{1,{spaces}}}", "", line) for line in lines]


def link_at(text: str, at: int, deepest: int = 1) -> tuple[int, str, int] | None:
    """The link whose [ is at ``at``: where its text ends, its address, and where it ends. ``deepest`` is how deep
    brackets may be in it: 2 for an image, whose caption may have links."""
    depth = 1
    for sign in re.compile(rf"{OPAQUE}|[\[\]]", re.S).finditer(text, at + 1):
        depth += {"[": 1, "]": -1}.get(sign[0], 0)
        if depth > deepest:
            return None
        if not depth:
            target = TARGET.match(text, sign.start())
            return target and (sign.start(), target[1], target.end())
    return None


def address_of(url: str) -> str:
    """An address as a link in markdown can have it."""
    return url if TARGET.fullmatch(f"]({url})") else quote(url, safe=":/?#[]@!$&'*+,;=%")


def code_span(text: str) -> str:
    """A line of inline code: a ` in it is written \\`, and so a \\ before one or at the end is doubled."""
    return "`" + re.sub(r"(\\*)(`|\Z)", lambda found: found[1] * 2 + ("\\`" if found[2] else ""), text) + "`" if text else ""


def code_in(span: str) -> str:
    return re.sub(r"(\\+)(`|\Z)", lambda found: found[1][:len(found[1]) // 2] + found[2], span)


class Notion(App):
    """One workspace, as a connection sees it."""

    # http-client.ts sends what it is given: Notion validates.
    checks_arguments = False

    # The state, checked and indexed.

    def check_state(self) -> None:
        state = self.state
        if found := problem(DATA, state, "the data", {}):
            raise ValueError(found)
        self.now = f"{self.today}T00:00:00.000Z"
        # The number of the edit that last touched a thing in this run, kept beside the state: the time is the same for all.
        self.touched: dict[str, int] = getattr(self, "touched", {})
        self.users = {user["id"]: user for user in state["users"]}
        self.sources = {source["id"]: (source, database) for database in state["databases"] for source in database["data_sources"]}
        ids: set[str] = set()

        def claim(identifier: str) -> None:
            if not UUID.fullmatch(identifier) or len(identifier) != 36 or identifier != identifier.lower():
                raise ValueError(f"{identifier!r} is not a UUID in lower case with dashes")
            if identifier in ids:
                raise ValueError(f"the id {identifier} is used twice")
            ids.add(identifier)

        for thing in (state["workspace"], state["bot"], *state["users"], *state["databases"], *(source for source, _ in self.sources.values()), *state["pages"], *state["comments"]):
            claim(thing["id"])
        if len(self.sources) != sum(len(database["data_sources"]) for database in state["databases"]):
            raise ValueError("a data source's id is used twice")
        self.at: dict[str, Place] = {database["id"]: Place("database", database, None, None, None) for database in state["databases"]}
        for page in state["pages"]:
            up = self.sources[page["parent"]][1]["id"] if page["parent"] in self.sources else None
            self.at[page["id"]] = Place("page", page, None, up, page)
        placed: set[str] = set()

        def settle(blocks: list, holder: dict | None, page: dict, level: int = 1) -> None:
            if blocks and level > DEEPEST:
                raise ValueError(f"the page {page['id']} has blocks more than {DEEPEST} levels deep")
            for block in blocks:
                if str(block.get("type")) in STUBS and set(block) == {"id", "type"}:
                    inner = self.at.get(block["id"])
                    if inner is None or f"child_{inner.kind}" != block["type"] or block["id"] in placed:
                        raise ValueError(f"{block['id']} is not a {block['type']} that stands in one place")
                    if inner.kind == "page" and inner.item["parent"] != page["id"]:
                        raise ValueError(f"the page {block['id']} stands in {page['id']}, which is not its parent")
                    placed.add(block["id"])
                    self.at[block["id"]] = inner._replace(siblings=blocks, up=(holder or page)["id"])
                else:
                    self.check_block(block)
                    claim(block["id"])
                    if block.get("created", page["created"]) < page["created"] or block.get("edited", block.get("created", page["edited"])) > page["edited"]:
                        raise ValueError(f"the block {block['id']} was made before its page {page['id']} was, or edited after it")
                    self.at[block["id"]] = Place("block", block, blocks, (holder or page)["id"], page)
                    settle(block.get("children", []), block, page, level + 1)
                if misplaced(holder and holder["type"], block["type"]):
                    raise ValueError(f"the block {block['id']}, a {block['type']}, cannot stand where it does")
                if block["type"] == "table_row" and holder and len(block["cells"]) != holder["table_width"]:
                    raise ValueError(f"the row {block['id']} has not as many cells as its table has columns")

        for page in state["pages"]:
            settle(page["blocks"], None, page)
        for page in state["pages"]:
            row = page["parent"] in self.sources
            if page["parent"] != "workspace" and not row and page["id"] not in placed:
                raise ValueError(f"the page {page['id']} does not stand in its parent, {page['parent']}")
            if ("title" in page) == row or ("properties" in page) != row:
                raise ValueError(f"the page {page['id']} should have {'properties' if row else 'a title'} and no {'title' if row else 'properties'}")
        for place in self.at.values():
            if place.kind != "block":
                if place.up is not None and self.above(place) is None:
                    raise ValueError(f"{place.item['id']} is inside itself")
                self.check_look(place.item)
            self.check_made(place.item, place.kind == "block")
        for source, _ in self.sources.values():
            self.check_columns(source)
            for name, column in source["properties"].items():
                numbers = [page["properties"].get(name) for page in state["pages"] if page["parent"] == source["id"]] if column["type"] == "unique_id" else []
                if len({str(number) for number in numbers}) != len(numbers) or any(isinstance(number, int) and number < 1 for number in numbers):
                    raise ValueError(f"the numbers in {name!r} of {source['id']} are not all different, from 1 up")
        for page in state["pages"]:
            self.check_text(page.get("title", ""))
            if page["parent"] in self.sources:
                self.check_row(page)
        for database in state["databases"]:
            self.check_text(database["title"])
            self.check_text(database.get("description", ""))
        threads: dict[str, tuple] = {}
        for comment in state["comments"]:
            self.check_text(comment["text"])
            self.check_made({"created": comment["created"], "by": comment["by"]}, True)
            if comment["on"] not in self.at or self.at[comment["on"]].kind == "database":
                raise ValueError(f"the comment {comment['id']} is on {comment['on']}, which is no page or block")
            on = self.at[comment["on"]]
            if not comment["text"] or comment["created"] < on.item.get("created", on.page["created"]):
                raise ValueError(f"the comment {comment['id']} says nothing, or is older than what it is on")
            if comment["discussion"] in ids or threads.setdefault(comment["discussion"], (comment["on"], comment.get("resolved", False))) != (comment["on"], comment.get("resolved", False)):
                raise ValueError(f"the discussion {comment['discussion']} is not one thread in one place, open or resolved")
        for thread in threads:
            claim(thread)

    def above(self, place: Place) -> list[Place] | None:
        """What holds ``place``, the nearest first; None when it holds itself."""
        found, seen = [], {place.item["id"]}
        while place.up is not None:
            if place.up in seen:
                return None
            seen.add(place.up)
            found.append(place := self.at[place.up])
        return found

    def check_made(self, item: dict, inherits: bool) -> None:
        """Who made a thing and when; a block may leave that to its page."""
        created, edited = item.get("created"), item.get("edited")
        if inherits and edited is None:
            edited = created
        for time in (created, edited):
            if time is not None and not (TIME.fullmatch(time) and is_date(time) and time <= self.now):
                raise ValueError(f"{time!r} is not a time like 2026-05-01T09:00:00.000Z before the run's date, {self.today}")
        if created and edited and edited < created:
            raise ValueError(f"{item.get('id')} was edited before it was created")
        for who in (item.get("by"), item.get("editor")):
            if who is not None and who not in self.users and who != self.state["bot"]["id"]:
                raise ValueError(f"{who} is no user")

    def check_look(self, item: dict) -> None:
        for icon in (item.get("icon"), item.get("cover")):
            if icon is not None and not is_url(icon) and (icon == item.get("cover") or not is_emoji(icon)):
                raise ValueError(f"{icon!r} is neither an emoji nor a web address")

    def check_text(self, text: Any) -> None:
        if isinstance(text, str):
            return
        if not isinstance(text, list) or not text:
            raise ValueError(f"{text!r} is not a text, nor a list of its parts")
        for part in text:
            kind = next((key for key in ("text", "mention", "equation") if isinstance(part, dict) and key in part), None)
            allowed = {kind, "color", *MARKS} | ({"link"} if kind == "text" else set())
            fine = kind is not None and set(part) <= allowed and all(part[mark] is True for mark in MARKS if mark in part) and str(part.get("color", "default")) in COLORS
            if fine and kind == "mention":
                fine = isinstance(part["mention"], dict) and len(part["mention"]) == 1 and self.mentions(*next(iter(part["mention"].items())))
            elif fine:
                fine = isinstance(part[kind], str) and bool(part[kind]) and ("link" not in part or is_url(part["link"], link=True))
            if not fine:
                raise ValueError(f"{part!r} is not a part of a text")

    def mentions(self, kind: str, what: Any) -> bool:
        if kind == "date":
            return isinstance(what, dict) and set(what) <= {"start", "end", "time_zone"} and date_fault(what) is None
        if not isinstance(what, str):
            return False
        return what in self.users or what == self.state["bot"]["id"] if kind == "user" else kind in ("page", "database") and what in self.at and self.at[what].kind == kind

    def check_block(self, block: dict) -> None:
        fields = BLOCKS.get(str(block.get("type")))
        if fields is None or not isinstance(block.get("id"), str):
            raise ValueError(f"{compact(block)[:200]} is not a block this app models")
        if extra := set(block) - set(fields) - {"id", "type", "children", *MADE}:
            raise ValueError(f"the block {block['id']}, a {block['type']}, has no {sorted(extra)}")
        for name, kind in fields.items():
            if name not in block:
                if kind in ("file", "url", "width", "cells", "language"):
                    raise ValueError(f"the block {block['id']}, a {block['type']}, has no {name}")
                continue
            value = block[name]
            if kind == "text":
                self.check_text(value)
                continue
            fine = (
                str(value) in COLORS if kind == "color" else isinstance(value, bool) if kind == "boolean" else str(value) in LANGUAGES if kind == "language"
                else isinstance(value, str) and (is_emoji(value) or is_url(value)) if kind == "icon" else is_url(value) if kind in ("file", "url")
                else isinstance(value, int) and 0 < value <= MOST_ITEMS if kind == "width" else isinstance(value, int | float) and 0 < value <= 1 if kind == "ratio"
                else isinstance(value, list) if kind == "cells" else isinstance(value, str) and bool(value)
            )
            if not fine:
                raise ValueError(f"the {name} of the block {block['id']} cannot be {value!r}")
            for cell in value if kind == "cells" else []:
                self.check_text(cell)
        if found := problem({"type": "object", "properties": MADE}, {name: block[name] for name in MADE if name in block}, f"the block {block['id']}", {}):
            raise ValueError(found)
        children = block.get("children", [])
        if not isinstance(children, list) or not all(isinstance(child, dict) for child in children):
            raise ValueError(f"the children of the block {block['id']} are not a list of blocks")
        if len(children) < {"table": 1, "column_list": 2}.get(block["type"], 0):
            raise ValueError(f"the block {block['id']}, a {block['type']}, has too few children")
        # A heading that is no toggle any more may keep what it held, in the trash.
        if not can_hold(block) and not all(self.at[child["id"]].item.get("trashed") if str(child.get("id")) in self.at else child.get("trashed") for child in children):
            raise ValueError(f"the block {block['id']}, a {block['type']}, cannot have the children it has")

    def check_columns(self, source: dict) -> None:
        columns = source["properties"]
        self.check_text(source["name"])
        self.check_text(source.get("description", ""))
        kinds = [column["type"] for column in columns.values()]
        if kinds.count("title") != 1 or kinds.count("unique_id") > 1:
            raise ValueError(f"the data source {source['id']} should have one title column, and at most one unique_id")
        if len({column["id"] for column in columns.values()}) != len(columns):
            raise ValueError(f"two columns of the data source {source['id']} have one id")
        for name, column in columns.items():
            kind, where = column["type"], f"the column {name!r} of {source['id']}"
            if kind not in COLUMNS:
                raise ValueError(f"{where} is of type {kind}, which this app does not model")
            if (column["id"] == "title") != (kind == "title") or not re.fullmatch(r"[\w.~-]+", column["id"], re.ASCII):
                raise ValueError(f"{where}: the id of the title is title, and any other is of letters and digits")
            takes = {"id", "type", "description"} | ({"options"} if kind in CHOICES else {"format"} if kind == "number" else {"prefix"} if kind == "unique_id" else {"data_source", "synced"} if kind == "relation" else set())
            if extra := set(column) - takes - ({"default"} if kind == "status" else set()):
                raise ValueError(f"{where} is of type {kind}, which has no {sorted(extra)}")
            options = column.get("options", [])
            if len({option["name"].casefold() for option in options}) != len(options) or len({option["id"] for option in options}) != len(options):
                raise ValueError(f"{where} has two options of one name or id")
            for option in options:
                if "," in option["name"] or not option["name"].strip() or option.get("color", "default") not in OPTION_COLORS or ("group" in option) != (kind == "status") or option.get("group", "To-do") not in GROUPS:
                    raise ValueError(f"{where}: {option} is not an option of a {kind}")
            if "default" in column and column["default"] not in [option["name"] for option in options]:
                raise ValueError(f"{where}: its default is none of its options")
            if column.get("format", "number") not in NUMBERS:
                raise ValueError(f"{where}: there is no format {column['format']}")
            if kind == "relation":
                if column.get("data_source") not in self.sources:
                    raise ValueError(f"{where} should point to a data source of the data")
                if "synced" in column:
                    other = self.column_of(self.sources[column["data_source"]][0], column["synced"])
                    if other is None or other[1].get("synced") != column["id"] or other[1].get("data_source") != source["id"]:
                        raise ValueError(f"{where}: its other side is not a relation back to it")

    def check_row(self, page: dict) -> None:
        columns = self.sources[page["parent"]][0]["properties"]
        for name, column in columns.items():
            if column["type"] == "unique_id" and not isinstance(page["properties"].get(name), int):
                raise ValueError(f"the row {page['id']} has no number in {name!r}")
        for name, value in page["properties"].items():
            column = columns.get(name)
            kind = column and column["type"]
            if column is None or kind in FILLED - {"unique_id"}:
                raise ValueError(f"the row {page['id']} cannot have a value in {name!r}")
            names = [option["name"] for option in column.get("options", [])]
            if kind in ("title", "rich_text"):
                self.check_text(value)
                fine = True
            elif kind in ("number", "unique_id"):
                fine = isinstance(value, int if kind == "unique_id" else (int, float)) and not isinstance(value, bool) and is_finite(value)
            elif kind == "checkbox":
                fine = isinstance(value, bool)
            elif kind in ("select", "status"):
                fine = value in names
            elif kind == "date":
                fine = self.mentions("date", value)
            elif kind in ("url", "email", "phone_number"):
                fine = isinstance(value, str) and bool(value)
            elif not isinstance(value, list):
                fine = False
            elif kind == "files":
                fine = all(problem(closed({"name": TEXT, "url": TEXT}), file, "file", {}) is None and is_url(file["url"]) for file in value)
            else:
                allowed = names if kind == "multi_select" else [*self.users, self.state["bot"]["id"]] if kind == "people" else self.at
                fine = all(isinstance(item, str) and item in allowed for item in value) and len(set(value)) == len(value)
            if not fine:
                raise ValueError(f"{value!r} cannot be in {name!r}, a {kind}, in the row {page['id']}")
            if kind == "relation":
                for other in value:
                    if self.at[other].item.get("parent") != column["data_source"]:
                        raise ValueError(f"the row {page['id']} relates to {other}, which is no row of {column['data_source']}")
                    if "synced" in column and page["id"] not in self.at[other].item["properties"].get(self.column_of(self.sources[column["data_source"]][0], column["synced"])[0], []):
                        raise ValueError(f"the row {page['id']} relates to {other}, which does not relate back")

    # Finding, naming and marking things.

    def new_id(self) -> str:
        made = str(uuid.UUID(bytes=hashlib.sha256(f"notion {self.today} {self.new_number()}".encode()).digest()[:16], version=4))
        return made if made not in self.at else self.new_id()

    def new_key(self, taken: Any) -> str:
        """The id of a new column or option: four letters or digits none of ``taken`` is."""
        made = hashlib.sha256(f"key {self.new_number()}".encode()).hexdigest()[:4]
        return made if made not in taken else self.new_key(taken)

    def lost(self, kind: str, identifier: str) -> ToolError:
        message = f'Could not find {kind} with ID: {identifier}. Make sure the relevant pages and databases are shared with your connection "{self.state["bot"]["name"]}".'
        return failure(message, "object_not_found", 404)

    def find(self, kind: str, identifier: str) -> Place:
        """A page or a database, or, for ``block``, anything in a page's content or a page itself."""
        place = self.at.get(identifier)
        if place is None or (kind != "block" and place.kind != kind):
            raise self.lost(kind, identifier)
        return place

    def source(self, identifier: str) -> dict:
        if identifier not in self.sources:
            raise self.lost("data_source", identifier)
        return self.sources[identifier][0]

    def gone(self, place: Place) -> bool:
        """Whether it, or anything that holds it, is in the trash."""
        return any(held.item.get("trashed") for held in (place, *self.above(place)))

    def editable(self, place: Place) -> None:
        if place.item.get("trashed"):
            raise failure("Can't edit block that is archived. You must unarchive the block before editing.")
        if self.gone(place):
            raise failure("Can't edit page on block with an archived ancestor. You must unarchive the ancestor before editing page.")

    def touch(self, *items: dict | None) -> None:
        for item in items:
            if item is not None:
                item["edited"], item["editor"] = self.now, self.state["bot"]["id"]
                self.touched[item["id"]] = 1 + max(self.touched.values(), default=0)

    def born(self) -> dict:
        return {"created": self.now, "edited": self.now, "by": self.state["bot"]["id"]}

    def recency(self, item: dict) -> tuple:
        return item["edited"], self.touched.get(item["id"], 0)

    def live(self, blocks: list) -> list:
        return [block for block in blocks if not self.at[block["id"]].item.get("trashed")]

    def title(self, item: dict) -> str | list:
        """The title of a page or a database."""
        if item.get("parent") not in self.sources:
            return item["title"]
        columns = self.sources[item["parent"]][0]["properties"]
        return item["properties"].get(next(name for name, column in columns.items() if column["type"] == "title"), "")

    def column_of(self, source: dict, key: str) -> tuple[str, dict] | None:
        """A column by its name or id."""
        columns = source["properties"]
        if key in columns:
            return key, columns[key]
        return next(((name, column) for name, column in columns.items() if column["id"] == unquote(key)), None)

    # Showing things as the API does.

    def plain(self, text: str | list) -> str:
        return "".join(self.plain_part(part) for part in parts(text))

    def plain_part(self, part: dict) -> str:
        if "mention" not in part:
            return part.get("text") or part["equation"]
        [(kind, what)] = part["mention"].items()
        if kind == "date":
            return what["start"] + (f" → {what['end']}" if what.get("end") else "")
        if kind == "user":
            return "@" + self.user_name(what)
        return self.plain(self.title(self.at[what].item)) or "Untitled"

    def user_name(self, identifier: str) -> str:
        return self.users[identifier]["name"] if identifier in self.users else self.state["bot"]["name"]

    def show_text(self, text: str | list) -> list[dict]:
        shown = []
        for part in parts(text):
            href = part.get("link")
            if "text" in part:
                body: dict = {"type": "text", "text": {"content": part["text"], "link": {"url": href} if href else None}}
            elif "equation" in part:
                body = {"type": "equation", "equation": {"expression": part["equation"]}}
            else:
                [(kind, what)] = part["mention"].items()
                body = {"type": "mention", "mention": {"type": kind, kind: show_date(what) if kind == "date" else self.show_user(what) if kind == "user" else {"id": what}}}
                href = f"https://app.notion.com/p/{what.replace('-', '')}" if kind in ("page", "database") else None
            marks = {**{mark: part.get(mark, False) for mark in MARKS}, "color": part.get("color", "default")}
            shown.append({**body, "annotations": marks, "plain_text": self.plain_part(part), "href": href})
        return shown

    def show_user(self, identifier: str) -> dict:
        if identifier not in self.users:
            bot, workspace = self.state["bot"], self.state["workspace"]
            owner = {"owner": {"type": "workspace", "workspace": True}, "workspace_name": workspace["name"], "workspace_id": workspace["id"]}
            return {"object": "user", "id": bot["id"], "name": bot["name"], "avatar_url": None, "type": "bot", "bot": owner}
        user = self.users[identifier]
        return {"object": "user", "id": identifier, "name": user["name"], "avatar_url": None, "type": "person", "person": {"email": user["email"]}}

    def show_made(self, item: dict, page: dict | None = None) -> dict:
        """The times and authors of a thing; a block without its own has its page's."""
        page = page or item
        created, edited = item.get("created", page["created"]), item.get("edited", item.get("created", page["edited"]))
        by = item.get("by", page["by"])
        editor = item.get("editor", by if "by" in item else page.get("editor", by))
        return {"created_time": created, "last_edited_time": edited, "created_by": {"object": "user", "id": by}, "last_edited_by": {"object": "user", "id": editor}}

    def show_parent(self, place: Place) -> dict:
        if place.up is None:
            return {"type": "workspace", "workspace": True}
        if place.kind == "page" and place.item["parent"] in self.sources:
            return {"type": "data_source_id", "data_source_id": place.item["parent"], "database_id": place.up}
        kind = "page_id" if self.at[place.up].kind == "page" else "block_id"
        return {"type": kind, kind: place.up}

    def address(self, item: dict) -> str:
        slug = re.sub(r"[^A-Za-z0-9]+", "-", self.plain(self.title(item))).strip("-")
        return f"https://app.notion.com/p/{slug + '-' if slug else ''}{item['id'].replace('-', '')}"

    def show_place(self, place: Place) -> dict:
        """What a page and a database both have."""
        item, trashed = place.item, place.item.get("trashed", False)
        return {
            **self.show_made(item), "cover": show_icon(item.get("cover")), "icon": show_icon(item.get("icon")), "parent": self.show_parent(place),
            "archived": trashed, "in_trash": trashed, "url": self.address(item), "public_url": None,
        }

    def show_page(self, page: dict, only: list | None = None) -> dict:
        place = self.at[page["id"]]
        if page["parent"] in self.sources:
            columns = self.sources[page["parent"]][0]["properties"]
            shown = {name: self.show_value(page, name, column) for name, column in columns.items() if only is None or column["id"] in only}
        else:
            shown = {"title": {"id": "title", "type": "title", "title": self.show_text(page["title"])}} if only is None or "title" in only else {}
        return {"object": "page", "id": page["id"], **self.show_place(place), "is_locked": page.get("locked", False), "properties": shown}

    def show_database(self, database: dict) -> dict:
        return {
            "object": "database", "id": database["id"], "title": self.show_text(database["title"]), "description": self.show_text(database.get("description", "")),
            **self.show_place(self.at[database["id"]]), "is_inline": database.get("inline", False),
            "data_sources": [{"id": source["id"], "name": self.plain(source["name"])} for source in database["data_sources"]],
        }

    def show_source(self, identifier: str) -> dict:
        source, database = self.sources[identifier]
        place = self.show_place(self.at[database["id"]])
        return {
            "object": "data_source", "id": identifier, "title": self.show_text(source["name"]), "description": self.show_text(source.get("description", "")), **place,
            "parent": {"type": "database_id", "database_id": database["id"]}, "database_parent": place["parent"], "is_inline": database.get("inline", False),
            "properties": {name: self.show_column(name, column) for name, column in source["properties"].items()},
        }

    def show_column(self, name: str, column: dict) -> dict:
        kind, settings = column["type"], {}
        if kind in CHOICES:
            settings["options"] = [{**self.show_option(option), "description": option.get("description")} for option in column.get("options", [])]
        if kind == "status":
            settings["default_option"] = column.get("default")
            settings["groups"] = [{
                "id": str(uuid.UUID(bytes=hashlib.sha256(f"{column['id']} {group}".encode()).digest()[:16], version=4)), "name": group, "color": color,
                "option_ids": [option["id"] for option in column.get("options", []) if option["group"] == group],
            } for group, color in GROUPS.items()]
        elif kind == "number":
            settings["format"] = column.get("format", "number")
        elif kind == "unique_id":
            settings["prefix"] = column.get("prefix")
        elif kind == "relation":
            target, database = self.sources[column["data_source"]]
            settings.update({"database_id": database["id"], "data_source_id": target["id"]})
            if "synced" in column:
                other = self.column_of(target, column["synced"])
                settings.update({"type": "dual_property", "dual_property": {"synced_property_name": other[0], "synced_property_id": column["synced"]}})
            else:
                settings.update({"type": "single_property", "single_property": {}})
        return {"id": column["id"], "name": name, "description": column.get("description"), "type": kind, kind: settings}

    @staticmethod
    def show_option(option: dict) -> dict:
        return {"id": option["id"], "name": option["name"], "color": option.get("color", "default")}

    def held(self, page: dict, name: str, column: dict) -> Any:
        """The value of a column in a row, as the data file has it: None, an empty text or an empty list when it has none.
        A status that is not set is its column's default, and a relation shows no page in the trash."""
        kind = column["type"]
        if kind in ("created_time", "last_edited_time"):
            return {"start": page["created" if kind == "created_time" else "edited"]}
        if kind in ("created_by", "last_edited_by"):
            return [page["by"] if kind == "created_by" else page.get("editor", page["by"])]
        value = page["properties"].get(name)
        if value is None:
            return column.get("default") if kind == "status" else "" if kind in ("title", "rich_text") else False if kind == "checkbox" else [] if kind in ("multi_select", "people", "relation", "files") else None
        return [other for other in value if not self.gone(self.at[other])] if kind == "relation" else value

    def show_items(self, kind: str, value: Any) -> list:
        """A value that is a list to the API, item by item."""
        if kind in ("title", "rich_text"):
            return self.show_text(value)
        return [self.show_user(person) for person in value] if kind == "people" else [{"id": page} for page in value]

    def show_value(self, page: dict, name: str, column: dict) -> dict:
        kind, value = column["type"], self.held(page, name, column)
        shown: dict = {"id": column["id"], "type": kind}
        if kind in ("title", "rich_text", "people", "relation"):
            shown[kind] = self.show_items(kind, value)
            if kind == "relation":
                # page-property-values, "Paginated page properties".
                shown.update({"relation": shown[kind][:25], "has_more": len(value) > 25})
        elif kind in CHOICES:
            options = {option["name"]: self.show_option(option) for option in column.get("options", [])}
            shown[kind] = [options[one] for one in value] if kind == "multi_select" else options.get(value)
        elif kind == "date":
            shown[kind] = show_date(value)
        elif kind in ("created_time", "last_edited_time"):
            shown[kind] = value["start"]
        elif kind in ("created_by", "last_edited_by"):
            shown[kind] = {"object": "user", "id": value[0]}
        elif kind == "unique_id":
            shown[kind] = {"prefix": column.get("prefix"), "number": value}
        elif kind == "files":
            shown[kind] = [{"name": file["name"], "type": "external", "external": {"url": file["url"]}} for file in value]
        else:
            shown[kind] = value
        return shown

    def show_block(self, place: Place) -> dict:
        """A block; a page or a database is the block it is in its parent."""
        item, trashed = place.item, place.item.get("trashed", False)
        if place.kind == "block":
            kind = item["type"]
            fields: dict = {}
            for name, holds in BLOCKS[kind].items():
                value = item.get(name, EMPTY.get(holds))
                if holds == "text":
                    fields["rich_text" if name == "text" else name] = self.show_text(value)
                elif holds == "file":
                    fields.update({"type": "external", "external": {"url": value}})
                elif holds == "icon":
                    fields[name] = show_icon(value)
                elif holds == "cells":
                    fields[name] = [self.show_text(cell) for cell in value]
                elif value is not None:
                    fields[name] = value
            children = bool(self.live(item.get("children", [])))
        else:
            kind = f"child_{place.kind}"
            fields = {"title": self.plain(self.title(item))}
            children = place.kind == "page" and bool(self.live(item["blocks"]))
        return {
            "object": "block", "id": item["id"], "parent": self.show_parent(place), **self.show_made(item, place.page), "has_children": children,
            "archived": trashed, "in_trash": trashed, "type": kind, kind: fields,
        }

    def show_comment(self, comment: dict) -> dict:
        kind, bot = "page_id" if self.at[comment["on"]].kind == "page" else "block_id", comment["by"] == self.state["bot"]["id"]
        return {
            "object": "comment", "id": comment["id"], "parent": {"type": kind, kind: comment["on"]}, "discussion_id": comment["discussion"], "created_time": comment["created"],
            "last_edited_time": comment["created"], "created_by": {"object": "user", "id": comment["by"]}, "rich_text": self.show_text(comment["text"]),
            "display_name": {"type": "connection" if bot else "user", "resolved_name": self.user_name(comment["by"])},
        }

    def paged(self, kind: str, items: list, show: Callable, start_cursor: Any, page_size: Any, where: str, keys: list[str] | None = None) -> dict:
        """One page of a list (reference/pagination). The cursor is the id of the first item of the next."""
        if where == "query" and isinstance(page_size, str) and re.fullmatch(r"\d{1,9}", page_size, re.ASCII):
            page_size = int(page_size)
        size = expect(100 if page_size is MISSING else page_size, int, f"{where}.page_size", "a number")
        if not 1 <= size <= 100:
            raise unfit(f"{where}.page_size", "≥ `1`" if size < 1 else "≤ `100`", size)
        keys = keys or [item["id"] for item in items]
        first = 0
        if start_cursor is not MISSING:
            cursor = expect(start_cursor, str, f"{where}.start_cursor", "a string")
            if cursor not in keys:
                raise failure(f"The start_cursor provided is invalid: {cursor}")
            first = keys.index(cursor)
        more = first + size < len(items)
        return {"object": "list", "results": [show(item) for item in items[first:first + size]], "next_cursor": keys[first + size] if more else None, "has_more": more, "type": kind, kind: {}}

    # Reading what a request writes.

    def read_text(self, value: Any, path: str) -> str | list:
        found = []
        for index, part in enumerate(a_list(value, path)):
            at = f"{path}[{index}]"
            an_object(part, at, {"type", "text", "mention", "equation", "annotations", "plain_text", "href"})
            kind = part.get("type", next((key for key in ("text", "mention", "equation") if key in part), "text"))
            one_of(kind, {"text", "mention", "equation"}, f"{at}.type")
            body = an_object(part.get(kind, MISSING), f"{at}.{kind}")
            read: dict = {}
            if kind == "text":
                an_object(body, f"{at}.text", {"content", "link"})
                read["text"] = expect(body.get("content", MISSING), str, f"{at}.text.content", "a string")
                if len(read["text"]) > MOST_CHARACTERS:
                    raise unfit(f"{at}.text.content.length", f"≤ `{MOST_CHARACTERS}`", len(read["text"]))
                if body.get("link") is not None:
                    read["link"] = a_url(an_object(body["link"], f"{at}.text.link", {"url", "type"}).get("url", MISSING), f"{at}.text.link.url", link=True)
            elif kind == "equation":
                read["equation"] = a_text(an_object(body, f"{at}.equation", {"expression"}).get("expression", MISSING), f"{at}.equation.expression", 1000)
            else:
                read["mention"] = self.read_mention(body, f"{at}.mention")
            marks = an_object(part.get("annotations", {}), f"{at}.annotations", {*MARKS, "color"})
            for mark, on in marks.items():
                if mark == "color":
                    one_of(on, COLORS, f"{at}.annotations.color")
                elif not isinstance(on, bool):
                    raise unfit(f"{at}.annotations.{mark}", "a boolean", on)
            read.update({mark: on for mark, on in marks.items() if on not in (False, "default")})
            found.append(read)
        return tidy(found)

    def read_mention(self, body: dict, path: str) -> dict:
        kind = body.get("type", next((key for key in ("user", "page", "database", "date") if key in body), MISSING))
        one_of(kind, {"user", "page", "database", "date"}, f"{path}.type")
        if kind == "date":
            return {"date": read_date(body.get("date", MISSING), f"{path}.date")}
        what = uuid_of(an_object(body.get(kind, MISSING), f"{path}.{kind}").get("id", MISSING), f"{path}.{kind}.id")
        if not self.mentions(kind, what):
            raise self.lost(kind, what)
        return {kind: what}

    def read_field(self, kind: str, value: Any, path: str) -> Any:
        """One field of a block, as the data file has it."""
        if kind == "text":
            return self.read_text(value, path)
        if kind == "icon":
            return None if value is None else read_icon(value, path)
        if kind == "cells":
            return [self.read_text(cell, f"{path}[{index}]") for index, cell in enumerate(a_list(value, path))]
        if kind == "file":
            return a_url(an_object(value, path, {"url"}).get("url", MISSING), f"{path}.url")
        if kind == "url":
            return a_url(value, path)
        if kind == "boolean":
            return expect(value, bool, path, "a boolean")
        if kind in ("color", "language"):
            return one_of(value, COLORS if kind == "color" else LANGUAGES, path)
        if kind == "width":
            if not 1 <= expect(value, int, path, "a number") <= MOST_ITEMS:
                raise unfit(path, f"between `1` and `{MOST_ITEMS}`", value)
            return value
        if kind == "ratio":
            if not 0 < number_of(value, path) <= 1:
                raise unfit(path, "greater than `0` and at most `1`", value)
            return value
        return a_text(value, path)

    def read_fields(self, kind: str, body: Any, path: str, new: bool) -> dict:
        """The fields of a block of type ``kind`` a request gives; ``new`` when it must give all that a block needs."""
        fields = {"rich_text" if name == "text" else "external" if holds == "file" else name: (name, holds) for name, holds in BLOCKS[kind].items()}
        an_object(body, path, {*fields, *({"type"} if "external" in fields else ()), *({"children"} if new else ())})
        if body.get("type", "external") != "external":
            raise unfit(f"{path}.type", '`"external"`', body["type"])
        for given, (name, _) in fields.items():
            if new and given not in body and name not in OPTIONAL:
                raise unfit(f"{path}.{given}", "defined")
        return {name: self.read_field(holds, body[given], f"{path}.{given}") for given, (name, holds) in fields.items() if given in body}

    def read_blocks(self, value: Any, path: str, holder: str | None, level: int, count: list[int]) -> list[dict]:
        """New blocks for a block of type ``holder`` (None for a page), without ids. ``level`` is how deep in the request."""
        found = []
        for index, given in enumerate(a_list(value, path)):
            at = f"{path}[{index}]"
            an_object(given, at)
            kind = one_of(given.get("type", next((key for key in given if key in BLOCKS), MISSING)), {*BLOCKS, *STUBS}, f"{at}.type")
            if kind in STUBS or kind == "link_preview":
                raise failure(f"{at}: a {kind} cannot be created as a block.")
            an_object(given, at, {"object", "type", kind})
            body = given.get(kind, MISSING)
            block = {"type": kind, **self.read_fields(kind, body, f"{at}.{kind}", new=True)}
            count[0] += 1
            if count[0] > MOST_BLOCKS:
                raise failure(f"{path.split('[')[0]} failed validation: a request can have at most {MOST_BLOCKS} blocks.")
            if misplaced(holder, kind):
                raise failure(f"body failed validation: {at}: a {kind} block cannot be a child of a {holder or 'page'}.")
            children = body.get("children", [])
            if children:
                if level == 2 or not can_hold(block):
                    raise unfit(f"{at}.{kind}.children", "not present", children)
                block["children"] = self.read_blocks(children, f"{at}.{kind}.children", kind, level + 1, count)
            held = block.get("children", [])
            if kind == "table" and (not held or any(len(row["cells"]) != block["table_width"] for row in held)):
                raise failure(f"body failed validation: {at}.table.children should be rows of table_width cells, at least one.")
            if kind == "column_list" and (len(held) < 2 or not all(column.get("children") for column in held)):
                raise failure(f"body failed validation: {at}.column_list.children should be at least two columns, each with at least one child.")
            found.append(self.trimmed(block))
        return found

    @staticmethod
    def trimmed(block: dict) -> dict:
        """A block without the fields that say nothing."""
        fields = BLOCKS[block["type"]]
        return {name: value for name, value in block.items() if name not in fields or fields[name] not in EMPTY or value != EMPTY[fields[name]]}

    def settled(self, blocks: list[dict]) -> list[dict]:
        """New blocks with ids and times."""
        return [{"id": self.new_id(), **block, **({"children": self.settled(block["children"])} if "children" in block else {}), **self.born()} for block in blocks]

    def read_value(self, name: str, column: dict, given: Any, path: str) -> Any:
        """A row's value as a request gives it, as the data file has it; None empties it. A select's new option is the name
        read, which put_row adds to the column."""
        kind = column["type"]
        an_object(given, path)
        if kind in FILLED:
            raise failure(f"{name} is a {kind} property, which cannot be updated.")
        if kind not in given:
            raise failure(f"{name} is expected to be {kind}.")
        an_object(given, path, {"id", "name", "type", "has_more", kind})
        value, path = given[kind], f"{path}.{kind}"
        if kind in ("title", "rich_text"):
            return self.read_text(value, path) or None
        if kind == "checkbox":
            return expect(value, bool, path, "a boolean") or None
        if kind in ("multi_select", "people", "relation", "files"):
            most = 1000 if kind == "people" else MOST_ITEMS
            read = [self.read_item(kind, name, column, item, f"{path}[{index}]") for index, item in enumerate(a_list(value, path, most))]
            return [item for index, item in enumerate(read) if item not in read[:index]] or None
        if value is None:
            return None
        if kind in ("select", "status"):
            return self.read_option(kind, name, column, value, path)
        if kind == "date":
            return read_date(value, path)
        if kind == "number":
            return number_of(value, path)
        return a_text(value, path, MOST_CHARACTERS if kind == "url" else 200)

    def read_item(self, kind: str, name: str, column: dict, given: Any, path: str) -> Any:
        if kind == "multi_select":
            return self.read_option(kind, name, column, given, path)
        an_object(given, path)
        if kind == "files":
            an_object(given, path, {"name", "type", "external"})
            return {"name": a_text(given.get("name", MISSING), f"{path}.name", 100), "url": self.read_field("file", given.get("external", MISSING), f"{path}.external")}
        what = uuid_of(given.get("id", MISSING), f"{path}.id")
        if kind == "people":
            if not self.mentions("user", what):
                raise self.lost("user", what)
        elif self.find("page", what).item["parent"] != column["data_source"]:
            raise failure(f"{name} is a relation to the data source {column['data_source']}, which the page {what} is not in.")
        return what

    @staticmethod
    def read_option(kind: str, name: str, column: dict, given: Any, path: str) -> str:
        an_object(given, path, {"id", "name", "color", "description"})
        if "id" in given:
            if option := next((option for option in column.get("options", []) if option["id"] == given["id"]), None):
                return option["name"]
            raise failure(f"{name}: there is no {kind} option with id {compact(given['id'])}.")
        wanted = a_text(given.get("name", MISSING), f"{path}.name", 100)
        if option := option_named(column, wanted):
            return option["name"]
        if kind == "status":
            raise failure(f'Invalid status option. Status option "{wanted}" does not exist".')
        if "," in wanted or not wanted.strip():
            raise failure(f"Invalid {kind} option, commas not allowed: {wanted}" if "," in wanted else f"Invalid {kind} option: it has no name.")
        return wanted.strip()

    def read_row(self, source: dict, properties: Any) -> dict[str, Any]:
        """{column name: value} of a request to write a row."""
        read: dict[str, Any] = {}
        for key, given in an_object(properties, "body.properties").items():
            if (found := self.column_of(source, key)) is None:
                raise failure(f"{key} is not a property that exists.")
            if found[0] in read:
                raise failure(f"{found[0]} is given twice, by its name and its id.")
            # A title may be given as its text alone.
            whole = {"title": given} if found[1]["type"] == "title" and isinstance(given, list) else given
            read[found[0]] = self.read_value(*found, whole, f"body.properties.{key}")
        return read

    def read_title(self, properties: Any) -> str | list | None:
        """The title a request gives a page that is not a row; None when it gives none."""
        title = None
        for key, given in an_object(properties, "body.properties").items():
            if key != "title":
                raise failure(f"{key} is not a property that exists.")
            whole = given if isinstance(given, list) else an_object(given, "body.properties.title", {"id", "type", "title"}).get("title", MISSING)
            title = self.read_text(whole, "body.properties.title.title")
        return title

    def read_parent(self, parent: Any, kinds: tuple[str, ...]) -> tuple[str, Any]:
        an_object(parent, "body.parent", {"type", *kinds})
        given = [kind for kind in kinds if kind in parent]
        if len(given) != 1 or parent.get("type", given[0]) != given[0]:
            raise unfit("body.parent", f"an object with one of {', '.join(f'`{kind}`' for kind in kinds)}", parent)
        return given[0], parent[given[0]] if given[0] == "workspace" else uuid_of(parent[given[0]], f"body.parent.{given[0]}")

    def only_source(self, database: dict) -> dict:
        """The data source of a database that has one."""
        if len(database["data_sources"]) != 1:
            raise failure(f"Database {database['id']} has {len(database['data_sources'])} data sources. Use the data_source_id of one of them as the parent.")
        return database["data_sources"][0]

    # Writing.

    def put_row(self, page: dict, source: dict, values: dict[str, Any]) -> None:
        """Write values into a row, with the options they need and the other side of a two-way relation."""
        for name, value in values.items():
            column, before = source["properties"][name], page["properties"].get(name, [])
            for option in (value if column["type"] == "multi_select" else [value]) if column["type"] in CHOICES and value is not None else []:
                if option_named(column, option) is None:
                    options = column.setdefault("options", [])
                    options.append({"id": self.new_key([known["id"] for known in options]), "name": option})
                    self.touch(self.sources[source["id"]][1])
            if value is None:
                page["properties"].pop(name, None)
            else:
                page["properties"][name] = value
            if "synced" in column:
                self.reflect(page, column, set(before), set(value or []))

    def reflect(self, page: dict, column: dict, before: set, after: set) -> None:
        """Keep a two-way relation's other side: the rows ``page`` stopped or started to relate to."""
        name = self.column_of(self.sources[column["data_source"]][0], column["synced"])[0]
        for other in sorted(before ^ after):
            held = self.at[other].item["properties"]
            back = [one for one in held.get(name, []) if one != page["id"]] + ([page["id"]] if other in after else [])
            held.pop(name, None)
            if back:
                held[name] = back

    def number_row(self, page: dict, source: dict) -> None:
        for name, column in source["properties"].items():
            if column["type"] == "unique_id":
                page["properties"][name] = 1 + max((row["properties"].get(name, 0) for row in self.state["pages"] if row["parent"] == source["id"]), default=0)

    def detach(self, page: dict) -> None:
        """Take a page out of where it is, and out of the relations to it when it is a row."""
        place = self.at[page["id"]]
        if place.siblings is not None:
            place.siblings[:] = [block for block in place.siblings if block["id"] != page["id"]]
        for source, _ in self.sources.values():
            for name, column in source["properties"].items():
                if column["type"] == "relation" and column["data_source"] == page["parent"]:
                    for row in self.state["pages"]:
                        if row["parent"] == source["id"] and page["id"] in row["properties"].get(name, []):
                            row["properties"][name] = [other for other in row["properties"][name] if other != page["id"]]

    # The markdown (guides/data-apis/enhanced-markdown).

    def write_inline(self, text: str | list) -> str:
        runs: list[list[str]] = []
        after_equation = False
        for part in parts(text):
            signs, piece = self.write_part(part)
            if after_equation and re.match(r"\d", piece):
                # A $ before a digit is money's, not an equation's end.
                piece = f"<span>{piece}</span>"
            after_equation = "equation" in part
            if runs and runs[-1][0] == signs:
                runs[-1][1] += piece
            else:
                runs.append([signs, piece])
        return "".join(self.write_marked(signs, piece) for signs, piece in runs)

    @staticmethod
    def write_marked(signs: str, inner: str) -> str:
        """Spaces at an end stay outside the marks, which would not hold there."""
        lead, core, trail = re.fullmatch(r"(\s*)(.*?)(\s*)", inner, re.S).groups()
        return f"{lead}{signs}{core}{signs[::-1]}{trail}" if core else inner

    def write_part(self, part: dict) -> tuple[str, str]:
        """A part and the marks around it, which it may share with the parts beside it."""
        if "equation" in part:
            inner = "$" + part["equation"].strip().replace("$", r"\$") + "$"
        elif "mention" in part:
            [(kind, what)] = part["mention"].items()
            if kind == "date":
                fields = {}
                for name, text in (("start", what["start"]), ("end", what.get("end"))):
                    if text:
                        fields[name] = text[:10]
                        if len(text) > 10:
                            fields[f"{name}Time"] = text[11:]
                inner = "<mention-date" + "".join(f' {name}="{text}"' for name, text in fields.items()) + (f' timeZone="{what["time_zone"]}"' if what.get("time_zone") else "") + "/>"
            else:
                url = f"user://{what}" if kind == "user" else self.address(self.at[what].item)
                inner = f'<mention-{kind} url="{url}">{escaped(self.plain_part(part).removeprefix("@"))}</mention-{kind}>'
        elif part.get("code"):
            inner = "<br>".join(map(code_span, re.split(r"\r\n?|\n", part["text"])))
        else:
            inner = escaped(part["text"])
        signs = "".join(sign for mark, sign in (("strikethrough", "~~"), ("bold", "**"), ("italic", "*")) if part.get(mark))
        color = part.get("color", "default")
        looks = (' underline="true"' if part.get("underline") else "") + (f' color="{color.replace("_background", "_bg")}"' if color != "default" else "")
        if not looks and "link" not in part:
            return signs, inner
        core = self.write_marked(signs, inner)
        core = f"<span{looks}>{core}</span>" if looks else core
        return "", f"[{core}]({address_of(part['link'])})" if "link" in part else core

    def write_line(self, text: str | list) -> str:
        """A paragraph's line, which must not read as another block's."""
        line = self.write_inline(text)
        if numbered := NUMBERED.match(line):
            return f"{numbered[1]}\\{line[len(numbered[1]):]}"
        return "\\" + line if LINE_START.match(line) else line or "<empty-block/>"

    def write_blocks(self, blocks: list) -> list[str]:
        """Each block's markdown, its children's in it."""
        found, number = [], 0
        for block in blocks:
            number = number + 1 if block["type"] == "numbered_list_item" else 0
            found.append(self.write_block(block, number))
        return found

    def write_block(self, block: dict, number: int) -> str:
        kind, color = block["type"], block.get("color", "default").replace("_background", "_bg")
        if kind in STUBS:
            item = self.at[block["id"]].item
            tag, more = kind.removeprefix("child_"), f' inline="{str(item.get("inline", False)).lower()}"' if kind == "child_database" else ""
            return f'<{tag} url="{self.address(item)}"{more}>{escaped(self.plain(self.title(item)))}</{tag}>'
        if kind in UNKNOWN:
            return f'<unknown url="{self.address(self.at[block["id"]].page)}#{block["id"].replace("-", "")}" alt="{kind}"/>'
        children = ["\t" + line for child in self.write_blocks(self.live(block.get("children", []))) for line in child.split("\n")]
        attribute = f' color="{color}"' if color != "default" else ""
        toggle = 'toggle="true"' if block.get("is_toggleable") else ""
        suffix = f" {{{' '.join(filter(None, (toggle, attribute.strip())))}}}" if toggle or attribute else ""
        text = self.write_inline(block.get("text", ""))
        if kind == "code":
            code = self.plain(block.get("text", ""))
            fence = "`" * max(3, 1 + max((len(run) for run in re.findall("`+", code)), default=0))
            return f"{fence}{'' if block['language'] == 'plain text' else block['language']}\n{code}\n{fence}"
        if kind == "equation":
            return f"$$\n{block.get('expression', '')}\n$$"
        if kind == "divider":
            return "---"
        if kind == "table_of_contents":
            return f"<table_of_contents{attribute}/>"
        if kind == "image":
            return f"![{self.write_inline(block.get('caption', ''))}]({address_of(block['url'])})"
        if kind in ("audio", "video", "file", "pdf"):
            return f'<{kind} src="{block["url"].replace('"', "%22")}">{self.write_inline(block.get("caption", ""))}</{kind}>'
        if kind == "toggle":
            return "\n".join([f"<details{attribute}>", f"<summary>{text}</summary>", *children, "</details>"])
        if kind == "callout":
            icon = f' icon="{block["icon"].replace('"', "%22")}"' if "icon" in block else ""
            first = ["\t" + self.write_line(block.get("text", ""))] if text or children else []
            return "\n".join([f"<callout{icon}{attribute}>", *first, *children, "</callout>"])
        if kind in ("column_list", "column"):
            tag = "columns" if kind == "column_list" else "column"
            return "\n".join([f"<{tag}>", *children, f"</{tag}>"])
        if kind == "table":
            rows = []
            for row in self.live(block.get("children", [])):
                rows += ["\t<tr>", *(f"\t\t<td>{self.write_inline(cell)}</td>" for cell in row["cells"]), "\t</tr>"]
            header = "".join(f' {name}="true"' for name, field in (("header-row", "has_column_header"), ("header-column", "has_row_header")) if block.get(field))
            return "\n".join([f"<table{header}>", *rows, "</table>"])
        if kind == "table_row":
            return " | ".join(self.write_inline(cell) for cell in block["cells"])
        start = {
            "paragraph": "", "bulleted_list_item": "- ", "numbered_list_item": f"{number}. ", "to_do": "- [x] " if block.get("checked") else "- [ ] ", "quote": "> ",
        }.get(kind) if not kind.startswith("heading_") else "#" * int(kind[-1]) + " "
        first = start + text + suffix if kind != "paragraph" else self.write_line(block["text"]) + suffix if text else suffix.strip() or "<empty-block/>"
        return "\n".join([first, *children])

    def show_markdown(self, place: Place) -> dict:
        blocks = place.item["blocks"] if place.kind == "page" else [place.item]
        return {"object": "page_markdown", "id": place.item["id"], "markdown": "\n".join(self.write_blocks(self.live(blocks))), "truncated": False, "unknown_block_ids": []}

    def read_inline(self, text: str, look: dict | None = None) -> list[dict]:
        """The parts of a text in markdown, each with ``look`` besides its own marks. A mark that never closes is a text."""
        look, found, plain, at, unclosed = look or {}, [], [], 0, set()

        def add(part: dict | None = None) -> None:
            if plain:
                found.append({"text": "".join(plain), **look})
                plain.clear()
            if part:
                found.append(part)

        while at < len(text):
            sign, step = text[at], 1
            if sign == "\\" and at + 1 < len(text) and not text[at + 1].isalnum():
                plain.append(text[at + 1])
                step = 2
            elif sign == "`" and (match := CODE_SPAN.match(text, at)):
                add({"text": code_in(match[1]), **look, "code": True})
                step = len(match[0])
            elif sign == "$" and (match := EQUATION.match(text, at)):
                add({"equation": match[1].replace(r"\$", "$"), **{key: value for key, value in look.items() if key != "link"}})
                step = len(match[0])
            elif sign == "[" and "link" not in look and (linked := link_at(text, at)) and is_url(linked[1], link=True):
                add()
                found += self.read_inline(text[at + 1:linked[0]], {**look, "link": linked[1]})
                step = linked[2] - at
            elif sign == "<" and (match := re.compile(r"<br\s*/?>").match(text, at)):
                plain.append("\n")
                step = len(match[0])
            elif sign == "<" and (match := MENTION.match(text, at)):
                add({"mention": self.read_tag(match[1], attributes(match[2], *(("start", "startTime", "end", "endTime", "timeZone") if match[1] == "date" else ("url",)))), **{key: value for key, value in look.items() if key != "link"}})
                step = len(match[0])
            elif sign == "<" and (match := SPAN.match(text, at)) and (end := self.span_end(text, match.end())) is not None:
                given = attributes(match[1], "underline", "color")
                add()
                found += self.read_inline(text[match.end():end], {**look, **color_of(given.get("color")), **({"underline": True} if given.get("underline") == "true" else {})})
                step = end + len("</span>") - at
            elif sign == "<" and (match := TAG.match(text, at)):
                raise failure(f"The markdown has a tag that has no place there: {match[0]}. A < that is text is written \\<.")
            elif sign in "*~":
                for mark, marks in (("***", ("bold", "italic")), ("**", ("bold",)), ("*", ("italic",)), ("~~", ("strikethrough",))):
                    inner = at + len(mark)
                    if mark in unclosed or not text.startswith(mark, at) or inner >= len(text) or text[inner].isspace():
                        continue
                    if (end := self.mark_end(text, inner, mark)) is None:
                        unclosed.add(mark)
                        continue
                    add()
                    found += self.read_inline(text[inner:end], {**look, **dict.fromkeys(marks, True)})
                    step = end + len(mark) - at
                    break
                else:
                    plain.append(sign)
            else:
                plain.append(sign)
            at += step
        add()
        return found

    @staticmethod
    def span_end(text: str, at: int) -> int | None:
        depth = 1
        for tag in re.compile(rf"{OPAQUE}|<span\b|</span>", re.S).finditer(text, at):
            depth += {"<span": 1, "</span>": -1}.get(tag[0], 0)
            if not depth:
                return tag.start()
        return None

    @staticmethod
    def mark_end(text: str, at: int, mark: str) -> int | None:
        # Of * and **, the one that is not ``mark``, which may open and close inside it: ** in *a **b***.
        other, inside = 3 - len(mark), False
        for run in re.compile(rf"{OPAQUE}|{TARGET.pattern}|\*+|~~", re.S).finditer(text, at):
            if run[0][0] != mark[0]:
                continue
            length = len(run[0])
            if run.start() == at or text[run.start() - 1].isspace():
                inside = inside or length == other
            elif mark == "~~" or length >= 3:
                return run.start() + (other if inside else 0)
            elif length == other:
                inside = not inside
            elif length == len(mark):
                return run.start()
        return None

    def read_tag(self, kind: str, given: dict[str, str]) -> dict:
        if kind != "date":
            what = id_in(given.get("url", ""))
            if what is None or not self.mentions(kind, what):
                raise failure(f"The markdown mentions a {kind} that could not be found: {given.get('url', '')}")
            return {kind: what}
        value = {name: given[name] + (f"T{given[f'{name}Time']}" if given.get(f"{name}Time") else "") for name in ("start", "end") if given.get(name)}
        value |= {"time_zone": given["timeZone"]} if given.get("timeZone") else {}
        if date_fault(value):
            raise failure(f"The markdown has a date mention that is not a date: {compact(given)}")
        return {"date": value}

    def read_markdown(self, lines: list[str], level: int = 1) -> list[Item]:
        """The blocks of some lines, all of one level, whose children are a tab deeper."""
        if level > DEEPEST and any(line.strip() for line in lines):
            raise too_deep()
        found: list[Item] = []
        at = 0
        while at < len(lines):
            line, start = lines[at], at
            if not line.strip():
                at += 1
                continue
            if deeper(line):
                # Nothing above can hold these: they stand at this level.
                while at < len(lines) and (not lines[at].strip() or deeper(lines[at])):
                    at += 1
                found += self.read_markdown(shallower(lines[start:at]), level + 1)
                continue
            block, inner, at, refers = self.read_lines(lines, at)
            if inner is None:
                end = at
                while end < len(lines) and (not lines[end].strip() or deeper(lines[end])):
                    end += 1
                while end > at and not lines[end - 1].strip():
                    end -= 1
                inner = shallower(lines[at:end]) if can_hold(block) else []
                at = end if inner else at
            children = [Item("", {"type": "table_row", "cells": row}, []) for row in block.pop("rows", [])] or self.read_markdown(inner, level + 1)
            if block["type"] == "callout" and children and set(children[0].block) <= {"type", "text"} and children[0].block["type"] == "paragraph" and not children[0].children and "text" not in block:
                block |= {key: value for key, value in children.pop(0).block.items() if key == "text"}
            found.append(Item("\n".join(lines[start:at]), self.trimmed(block) if block["type"] in BLOCKS else block, children, refers))
        return found

    def read_lines(self, lines: list[str], at: int) -> tuple[dict, list[str] | None, int, str | None]:
        """The block that starts at a line: its fields, the lines of its children (None for those a tab deeper below it),
        where it ends, and the id of the block it stands for."""
        line = lines[at]

        def text(source: str) -> dict:
            return {"text": tidy(self.read_inline(source))}

        if fence := re.match(r"(`{3,})\s*([^`]*)$", line):
            end = next((index for index in range(at + 1, len(lines)) if lines[index].rstrip() == fence[1]), len(lines))
            language = fence[2].strip().lower() or "plain text"
            if language not in LANGUAGES:
                raise failure(f"The markdown has a code block in {language}, which is none of the languages: {', '.join(sorted(LANGUAGES))}")
            return {"type": "code", "text": "\n".join(lines[at + 1:end]), "language": language}, [], min(end + 1, len(lines)), None
        if line.strip() == "$$":
            end = next((index for index in range(at + 1, len(lines)) if lines[index].strip() == "$$"), len(lines))
            expression = "\n".join(lines[at + 1:end])
            return {"type": "equation", **({"expression": expression} if expression else {})}, [], min(end + 1, len(lines)), None
        if line.startswith("|"):
            return self.read_pipes(lines, at)
        if opened := re.match(rf"<(table|callout|details|columns|column){ATTRIBUTES}>", line):
            return self.read_element(lines, at, opened)
        if refers := REFERENCE.match(line):
            given = attributes(refers[2], "url", "inline", "icon", "alt")
            what = id_in(given.get("url", ""))
            return {"type": "unknown" if refers[1] == "unknown" else f"child_{refers[1]}"}, [], at + 1, what or given.get("url", "")
        if media := MEDIA.match(line):
            return {"type": media[1], "caption": tidy(self.read_inline(media[3])), "url": a_url(attributes(media[2], "src").get("src", ""), "markdown.src")}, [], at + 1, None
        if line.startswith("![") and (image := link_at(line, 1, 2)) and (rest := re.fullmatch(r"\s*(?:\{([^}]*)\})?\s*", line[image[2]:])):
            attributes(rest[1] or "")
            return {"type": "image", "caption": tidy(self.read_inline(line[2:image[0]])), "url": a_url(image[1], "markdown.src")}, [], at + 1, None
        if contents := re.match(rf"<table_of_contents{ATTRIBUTES}/>\s*$", line):
            return {"type": "table_of_contents", **color_of(attributes(contents[1], "color").get("color"))}, [], at + 1, None
        if re.match(r"<(?:synced_block|custom-block|meeting-notes)", line):
            raise failure("The markdown has a synced block, a custom block or a meeting note, which cannot be written here.")
        if re.match(r"<empty-block\s*/>\s*$", line):
            return {"type": "paragraph"}, None, at + 1, None
        if re.fullmatch(r"-{3,}\s*", line):
            return {"type": "divider"}, [], at + 1, None
        looks: dict = {}
        if suffix := SUFFIX.search(line):
            given = attributes(suffix[1], "color", *(["toggle"] if re.match("#{1,6} ", line) else []))
            looks, line = color_of(given.get("color")) | ({"is_toggleable": True} if given.get("toggle") == "true" else {}), line[:suffix.start()]
        if heading := re.match(r"(#{1,6})(?: (.*))?$", line):
            return {"type": f"heading_{min(len(heading[1]), 4)}", **text(heading[2] or ""), **looks}, None, at + 1, None
        if item := re.match(r"[-*+](?: (?:\[([ xX])\](?: |$))?(.*))?$", line):
            kind = {"type": "bulleted_list_item"} if item[1] is None else {"type": "to_do", **({"checked": True} if item[1] in "xX" else {})}
            return {**kind, **text(item[2] or ""), **looks}, None, at + 1, None
        if item := NUMBERED.match(line):
            return {"type": "numbered_list_item", **text(item[2] or ""), **looks}, None, at + 1, None
        if line.startswith(">") and line[1:2] in ("", " "):
            return {"type": "quote", **text(line[2:]), **looks}, None, at + 1, None
        return {"type": "paragraph", **text(line), **looks}, None, at + 1, None

    def read_table(self, rows: list[list[str]], **headers: bool) -> dict:
        """A table's fields, with its ``rows``, which read_markdown makes its children."""
        width = max(map(len, rows), default=0)
        if width > MOST_ITEMS:
            raise failure(f"The markdown has a table of more than {MOST_ITEMS} columns.")
        cells = [[tidy(self.read_inline(cell)) for cell in row] + [""] * (width - len(row)) for row in rows]
        return {"type": "table", "table_width": width, **headers, "rows": cells}

    def read_pipes(self, lines: list[str], at: int) -> tuple[dict, list[str] | None, int, str | None]:
        """A table as other markdown has it."""
        end = next((index for index in range(at, len(lines)) if not lines[index].startswith("|")), len(lines))
        rows = [[cell.strip() for cell in re.findall(r"((?:\\.|[^|\\])*)\|", line.rstrip().removeprefix("|") + ("" if line.rstrip().endswith("|") and len(line.rstrip()) > 1 else "|"))] for line in lines[at:end]]
        header = len(rows) > 1 and all(re.fullmatch(r":?-+:?", cell) for cell in rows[1])
        rows = [row for index, row in enumerate(rows) if not (header and index == 1)]
        return self.read_table(rows, **({"has_column_header": True} if header else {})), [], end, None

    def read_element(self, lines: list[str], at: int, opened: re.Match) -> tuple[dict, list[str] | None, int, str | None]:
        tag = opened[1]
        given = attributes(opened[2], *{"table": ("fit-page-width", "header-row", "header-column"), "callout": ("icon", "color"), "details": ("color",)}.get(tag, ()))
        depth, end = 0, None
        for index in range(at, len(lines)):
            depth += len(re.findall(rf"<{tag}(?=[\s>])", lines[index])) - lines[index].count(f"</{tag}>")
            if depth <= 0:
                end = index
                break
        if end is None:
            raise failure(f"The markdown has a <{tag}> that is never closed.")
        whole = "\n".join([lines[at][opened.end():], *lines[at + 1:end + 1]]) if end > at else lines[at][opened.end():]
        whole = whole[:whole.rindex(f"</{tag}>")]
        if tag == "table":
            for inner in re.findall(r"<(?:tr|t[dh]|col)\b([^>]*)>", whole):
                attributes(inner)
            rows = [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S) for row in re.findall(r"<tr[^>]*>(.*?)</tr>", whole, re.S)]
            headers = {field: True for name, field in (("header-row", "has_column_header"), ("header-column", "has_row_header")) if given.get(name) == "true"}
            return self.read_table(rows, **headers), [], end + 1, None
        block: dict = {"type": {"callout": "callout", "details": "toggle", "columns": "column_list", "column": "column"}[tag]}
        if tag in ("callout", "details"):
            block |= color_of(given.get("color"))
        if tag == "callout" and given.get("icon"):
            if not is_emoji(given["icon"]) and not is_url(given["icon"]):
                raise failure(f"The markdown has a callout whose icon is not an emoji: {given['icon']}")
            block["icon"] = given["icon"]
        if tag == "details" and (summary := re.search(r"[ \t]*<summary>(.*?)</summary>", whole, re.S)):
            block["text"] = tidy(self.read_inline(summary[1]))
            whole = whole[:summary.start()] + whole[summary.end():]
        inner = whole.split("\n")
        if all(deeper(line) for line in inner if line.strip()):
            inner = shallower(inner)
        return block, inner, end + 1, None

    def parsed(self, markdown: str) -> list[Item]:
        """A page's blocks, as markdown says them."""

        def check(items: list[Item], holder: str | None) -> None:
            for item in items:
                if misplaced(holder, item.block["type"]):
                    raise failure("The markdown has a <column> outside <columns>, or something else in <columns>.")
                check(item.children, item.block["type"])

        items = self.read_markdown(re.sub(r"\r\n?", "\n", markdown).split("\n"))
        check(items, None)
        return items

    def rewrite(self, page: dict, markdown: str, allowed: bool) -> None:
        """Make a page's content what the markdown says. What it leaves as it is stays the same block; of the others, one of
        the same type in the same place is changed, and the rest go to the trash. A page or a database inside is kept where
        the markdown refers to it, and goes to the trash only when that is ``allowed``."""
        items = self.parsed(markdown)
        inside: dict[str, dict] = {}

        def gather(blocks: list) -> None:
            for block in self.live(blocks):
                if block["type"] in STUBS | UNKNOWN:
                    inside[block["id"]] = block
                gather(block.get("children", []))

        def references(some: list[Item]) -> list[str]:
            return [what for item in some for what in ([item.refers] if item.refers is not None else references(item.children))]

        gather(page["blocks"])
        kept = references(items)
        if stray := next((what for index, what in enumerate(kept) if what not in inside or what in kept[:index]), None):
            raise failure(f"The markdown refers to {stray!r}, which is not one page, database or block already inside this page.")
        lost = [block for block in inside.values() if block["type"] in STUBS and block["id"] not in kept]
        if lost and not allowed:
            names = ", ".join(f"{self.plain(self.title(self.at[block['id']].item))} ({block['id']})" for block in lost)
            raise failure(f"This edit would delete child pages or databases: {names}. Set allow_deleting_content to true to allow it.")

        def discard(block: dict) -> dict:
            """A block for the trash, without what the markdown keeps elsewhere."""

            def left(blocks: list) -> list:
                return [{**one, **({"children": left(one["children"])} if "children" in one else {})} for one in blocks if one["id"] not in kept]

            self.at[block["id"]].item["trashed"] = True
            self.touch(self.at[block["id"]].item)
            if "children" in block:
                block["children"] = left(block["children"])
            return block

        def rebuild(blocks: list, some: list[Item]) -> list:
            live, made, dropped = self.live(blocks), [], [block for block in blocks if self.at[block["id"]].item.get("trashed")]
            texts = self.write_blocks(live)
            for change, a, b, c, d in difflib.SequenceMatcher(None, texts, [item.source for item in some], autojunk=False).get_opcodes():
                if change == "equal":
                    made += live[a:b]
                    continue
                spare = [block for block in live[a:b] if block["id"] not in kept]
                for item in some[c:d]:
                    if item.refers is not None:
                        made.append(inside[item.refers])
                        continue
                    if item.block["type"] == "table" and not (item.children and item.block["table_width"]):
                        # Only a table that lost its rows, and stays as it is, may have none.
                        raise failure("The markdown has a <table> without rows.")
                    old = next((block for block in spare if all(block.get(key) == item.block.get(key) for key in ("type", "table_width"))), None)
                    if item.block["type"] == "column_list" and len(item.children) < 2 and (old is None or len(self.live(old["children"])) > 1):
                        raise failure("The markdown has a <columns> with fewer than two <column>.")
                    if old is None:
                        block = {"id": self.new_id(), **item.block, **self.born()}
                        children = rebuild([], item.children)
                    else:
                        spare.remove(old)
                        block = {key: value for key, value in old.items() if key not in BLOCKS[old["type"]] or key == HIDDEN.get(old["type"])} | item.block
                        if old["type"] == "code" and isinstance(old.get("text"), list):
                            if self.plain(old["text"]) != item.block.get("text", ""):
                                raise failure(f"The code block {old['id']} has styled text, which this edit as markdown would lose. Change it with the endpoint for updating a block, or delete it first.")
                            block["text"] = old["text"]
                        children = rebuild(old.get("children", []), item.children)
                        self.touch(block)
                    block.pop("children", None)
                    made.append(block | ({"children": children} if children else {}))
                dropped += map(discard, spare)
            return made + dropped

        page["blocks"] = rebuild(page["blocks"], items)
        self.touch(page)

    def line_after(self, blocks: list[dict], line: int, first: int = 0, level: int = 0) -> tuple[int, int]:
        """The line after the innermost of some blocks that a line of their markdown is in, and how deep it stands.
        ``first`` is the line they start at."""
        for block, source in zip(blocks, self.write_blocks(blocks), strict=True):
            end = first + source.count("\n") + 1
            if line < end:
                children = self.live(block.get("children", [])) if block["type"] != "table" else []
                # The line that closes its tag.
                closing = end - (block["type"] in ("toggle", "callout", "column_list", "column"))
                start = closing - sum(child.count("\n") + 1 for child in self.write_blocks(children))
                return self.line_after(children, line, start, level + 1) if start <= line < closing else (end, level)
            first = end
        raise ValueError(f"line {line} is in none of the blocks")

    @staticmethod
    def span(markdown: str, chosen: Any, path: str) -> tuple[int, int]:
        """Where a selection "start...end" is in the markdown."""
        first, dots, last = a_text(chosen, path, 100_000).partition("...")
        if not first or (dots and not last):
            raise failure(f"{path} should name the text it starts with and the text it ends with, as in start...end: {chosen}")
        start = markdown.find(first)
        end = markdown.find(last, start + len(first)) if dots else start + len(first)
        if start < 0 or end < 0:
            raise failure(f"{path} matches no content on the page: {chosen}")
        return start, end + len(last)

    # Queries.

    def matcher(self, source: dict, given: Any, path: str, level: int = 0) -> Callable[[dict], bool]:
        """A filter, as a test of a row."""
        an_object(given, path)
        if joint := next((word for word in ("and", "or") if word in given), None):
            an_object(given, path, {joint})
            if level == 2:
                raise unfit(f"{path}.{joint}", "not present", given[joint])
            tests = [self.matcher(source, one, f"{path}.{joint}[{index}]", level + 1) for index, one in enumerate(a_list(given[joint], f"{path}.{joint}"))]
            return lambda row: not tests or (all if joint == "and" else any)(test(row) for test in tests)
        if "timestamp" in given:
            kind = one_of(given["timestamp"], {"created_time", "last_edited_time"}, f"{path}.timestamp")
            an_object(given, path, {"timestamp", kind, "type"})
            test = self.condition("date", {"type": kind}, kind, given.get(kind, MISSING), f"{path}.{kind}")
            return lambda row: test(self.held(row, kind, {"type": kind}))
        key = a_text(given.get("property", MISSING), f"{path}.property")
        if (found := self.column_of(source, key)) is None:
            raise failure(f"Could not find property with name or id: {key}")
        name, column = found
        kind = column["type"]
        family = {
            **dict.fromkeys(("title", "rich_text", "url", "email", "phone_number"), "rich_text"), **dict.fromkeys(("date", "created_time", "last_edited_time"), "date"),
            **dict.fromkeys(("people", "created_by", "last_edited_by"), "people"),
        }.get(kind, kind)
        asked = [field for field in given if field not in ("property", "type")]
        if len(asked) != 1:
            raise unfit(path, "an object with one filter condition", given)
        if asked[0] not in (kind, family):
            raise failure(f"database property {kind} does not match filter {asked[0]}")
        test = self.condition(family, column, name, given[asked[0]], f"{path}.{asked[0]}")
        return lambda row: test(self.held(row, name, column))

    def condition(self, family: str, column: dict, name: str, given: Any, path: str) -> Callable[[Any], bool]:
        """One condition, as a test of a value as the data file has it."""
        an_object(given, path)
        if len(given) != 1:
            raise unfit(path, "an object with exactly one operator", given)
        [(operator, wanted)] = given.items()
        path = f"{path}.{operator}"
        if operator in ("is_empty", "is_not_empty") and family not in ("checkbox", "unique_id"):
            if wanted is not True:
                raise unfit(path, "`true`", wanted)
            return lambda value: (value in (None, "", [])) == (operator == "is_empty")
        negative = operator.startswith("does_not_")
        base = {"does_not_equal": "equals", "does_not_contain": "contains"}.get(operator, operator)
        test: Callable[[Any], bool] | None = None
        if family == "date":
            return self.date_condition(operator, wanted, path)
        if family == "rich_text" and base in ("equals", "contains", "starts_with", "ends_with"):
            text = expect(wanted, str, path, "a string").casefold()
            compare = {"equals": str.__eq__, "contains": str.__contains__, "starts_with": str.startswith, "ends_with": str.endswith}[base]
            test = lambda value: compare(self.plain(value or "").casefold(), text)  # noqa: E731
        elif family in ("number", "unique_id") and base in ("equals", "greater_than", "less_than", "greater_than_or_equal_to", "less_than_or_equal_to"):
            number = number_of(wanted, path)
            test = lambda value: value is not None and (  # noqa: E731
                value == number and (base == "equals" or base.endswith("equal_to")) or value > number and base.startswith("greater") or value < number and base.startswith("less")
            )
        elif family == "checkbox" and base == "equals":
            expect(wanted, bool, path, "a boolean")
            test = lambda value: value == wanted  # noqa: E731
        elif family in ("people", "relation") and base == "contains":
            # No person is behind an internal connection's token: "me" is nobody.
            who = None if family == "people" and wanted == "me" else uuid_of(wanted, path)
            test = lambda value: who in value  # noqa: E731
        elif base == ("contains" if family == "multi_select" else "equals") and family in CHOICES:
            names: set[str] = set()
            for one in wanted if isinstance(wanted, list) else [wanted]:
                a_text(one, path)
                group = [option["name"] for option in column.get("options", []) if option.get("group", "").casefold() == one.casefold()]
                if option := option_named(column, one):
                    names.add(option["name"])
                elif family == "status" and one.casefold() in {known.casefold() for known in GROUPS}:
                    names.update(group)
                else:
                    raise failure(f'{family} option "{one}" not found for property "{name}".')
            test = lambda value: bool(names & set(value if isinstance(value, list) else [value]))  # noqa: E731
        if test is None:
            raise unfit(path, "not present", wanted)
        return lambda value: test(value) != negative

    def date_condition(self, operator: str, wanted: Any, path: str) -> Callable[[Any], bool]:
        today, day = self.today, timedelta(days=1)
        sunday = today - day * ((today.weekday() + 1) % 7)
        windows = {
            "past_week": (today - 7 * day, today), "past_month": (months_away(today, -1), today), "past_year": (months_away(today, -12), today),
            "this_week": (sunday, sunday + 6 * day), "next_week": (today, today + 7 * day), "next_month": (today, months_away(today, 1)), "next_year": (today, months_away(today, 12)),
        }

        def start(value: dict) -> datetime:
            return moment(value["start"], value.get("time_zone"))

        if operator in windows:
            an_object(wanted, path, set())
            first, last = windows[operator]
            return lambda value: value is not None and first <= start(value).date() <= last
        if operator not in ("equals", "before", "after", "on_or_before", "on_or_after"):
            raise unfit(path, "not present", wanted)
        named = {
            "today": today, "tomorrow": today + day, "yesterday": today - day, "one_week_ago": today - 7 * day, "one_week_from_now": today + 7 * day,
            "one_month_ago": months_away(today, -1), "one_month_from_now": months_away(today, 1),
        }
        text = named[wanted].isoformat() if isinstance(wanted, str) and wanted in named else wanted
        if not is_date(text):
            raise unfit(path, "a valid ISO 8601 date string", wanted)
        at = moment(text)

        def test(value: dict | None) -> bool:
            if value is None:
                return False
            # A date alone is a whole day.
            this, other = (start(value), at) if len(text) > 10 else (start(value).date(), at.date())
            return this == other and operator in ("equals", "on_or_before", "on_or_after") or this < other and operator.endswith("before") or this > other and operator.endswith("after")

        return test

    def sorted_rows(self, source: dict, rows: list[dict], sorts: Any) -> list[dict]:
        for index, sort in reversed(list(enumerate(a_list(sorts, "body.sorts")))):
            path = f"body.sorts[{index}]"
            an_object(sort, path, {"property", "timestamp", "direction"})
            backwards = one_of(sort.get("direction", MISSING), {"ascending", "descending"}, f"{path}.direction") == "descending"
            if "timestamp" in sort:
                an_object(sort, path, {"timestamp", "direction"})
                name = one_of(sort["timestamp"], {"created_time", "last_edited_time"}, f"{path}.timestamp")
                column = {"type": name}
            else:
                key = a_text(sort.get("property", MISSING), f"{path}.property")
                if (found := self.column_of(source, key)) is None:
                    raise failure(f"Could not find sort property with name or id: {key}")
                name, column = found
            held = [(row, self.held(row, name, column)) for row in rows]
            full = [(row, self.sort_key(row, column, value)) for row, value in held if value not in (None, "", [])]
            rows = [row for row, _ in sorted(full, key=lambda one: one[1], reverse=backwards)] + [row for row, value in held if value in (None, "", [])]
        return rows

    def sort_key(self, row: dict, column: dict, value: Any) -> Any:
        kind = column["type"]
        if kind in CHOICES:
            order = [option["name"] for option in column["options"]]
            return [order.index(one) for one in (value if isinstance(value, list) else [value])]
        if kind == "last_edited_time":
            return self.recency(row)
        if kind in ("date", "created_time"):
            return moment(value["start"], value.get("time_zone"))
        if kind in ("people", "created_by", "last_edited_by"):
            return [folded(self.user_name(one)) for one in value]
        if kind == "relation":
            return [folded(self.plain(self.title(self.at[one].item))) for one in value]
        if kind == "files":
            return [folded(file["name"]) for file in value]
        return value if kind in ("number", "unique_id", "checkbox") else folded(self.plain(value))

    def column_ids(self, source: dict | None, given: Any, path: str) -> list[str] | None:
        """The ids filter_properties asks for; None for all."""
        if given is MISSING:
            return None
        found = []
        for key in a_list([given] if isinstance(given, str) else given, path):
            column = self.column_of(source, a_text(key, path)) if source else ("title", {"id": "title"}) if key == "title" else None
            if column is None:
                raise failure(f"Could not find property with name or id: {key}")
            found.append(column[1]["id"])
        return found

    # Columns.

    def read_options(self, kind: str, column: dict, given: Any, path: str) -> list[dict]:
        """The options a request leaves a column, those it had kept with their ids and names."""
        found: list[dict] = []
        for index, option in enumerate(a_list(given, path, 1000)):
            at = f"{path}[{index}]"
            an_object(option, at, {"id", "name", "color", "description"} | ({"group"} if kind == "status" else set()))
            old = next((known for known in column.get("options", []) if known["id"] == option.get("id")), None) or option_named(column, option.get("name"))
            if old is None and "id" in option:
                raise failure(f"{at}: there is no option with id {compact(option['id'])}.")
            new = dict(old) if old else {"name": a_text(option.get("name", MISSING), f"{at}.name", 100).strip()}
            if "," in new["name"] or not new["name"]:
                raise unfit(f"{at}.name", "a name without commas", new["name"])
            if "color" in option:
                new["color"] = one_of(option["color"], OPTION_COLORS, f"{at}.color")
            if option.get("description") is not None:
                new["description"] = a_text(option["description"], f"{at}.description")
            elif "description" in option:
                new.pop("description", None)
            if kind == "status":
                new["group"] = one_of(option.get("group", new.get("group", "To-do")), GROUPS, f"{at}.group")
            if any(new["name"].casefold() == known["name"].casefold() for known in found):
                raise failure(f"{at}: the option {new['name']} is there twice.")
            found.append(new)
        for option in found:
            option.setdefault("id", self.new_key([known.get("id") for known in found]))
        return [{"id": option.pop("id"), **option} for option in found]

    def read_column(self, given: Any, old: dict | None, taken: list[str], path: str) -> dict:
        """A column as a request defines it, over the one it was."""
        kinds = [key for key in given if key not in ("id", "name", "type", "description")]
        if len(kinds) != 1 and not (old and not kinds):
            raise unfit(path, "an object with one property type", given)
        kind = kinds[0] if kinds else old["type"]
        if kind not in COLUMNS:
            raise failure(f"{path}: a property of type {kind} cannot be made in this workspace." if kind in ("formula", "rollup", "place", "button", "verification") else f"{path}.{kind} should be not present: it is no property type.")
        if given.get("type", kind) != kind:
            raise unfit(f"{path}.type", f'`"{kind}"`', given["type"])
        if old and (kind == "title") != (old["type"] == "title"):
            raise failure("The title property cannot be removed or changed to another type, and no other property can become the title.")
        settings = an_object(given.get(kind, {}), f"{path}.{kind}")
        same = old if old and old["type"] == kind else {}
        # A column that stays one of options keeps them unless others are given.
        before = [{key: value for key, value in option.items() if key != "group" or same} for option in old.get("options", [])] if old else []
        column = {"id": "title" if kind == "title" else old["id"] if old else self.new_key(taken), "type": kind}
        if description := given.get("description", (old or {}).get("description")):
            column["description"] = a_text(description, f"{path}.description")
        if kind in CHOICES:
            an_object(settings, f"{path}.{kind}", {"options", "groups", "default_option"} if kind == "status" else {"options"})
            if "groups" in settings or "default_option" in settings:
                raise failure(f"{path}.status: groups and the default option can only be changed in Notion.")
            column["options"] = self.read_options(kind, {"options": before}, settings["options"], f"{path}.{kind}.options") if "options" in settings else before
            if kind == "status" and not same and "options" not in settings:
                names = zip(("Not started", "In progress", "Done"), ("default", "blue", "green"), GROUPS, strict=True)
                made = [{"id": f"{column['id']}{index}", "name": name, "color": color, "group": group} for index, (name, color, group) in enumerate(names) if not option_named(column, name)]
                column["options"] = made + [{**option, "group": {"in progress": "In progress", "done": "Complete"}.get(option["name"].casefold(), "To-do")} for option in before]
                settings = {}
            default = same.get("default", "Not started" if kind == "status" else None)
            if kind == "status" and any(option["name"] == default for option in column["options"]):
                column["default"] = default
        elif kind == "number":
            column["format"] = one_of(an_object(settings, f"{path}.number", {"format"}).get("format", same.get("format", "number")), NUMBERS, f"{path}.number.format")
        elif kind == "unique_id":
            prefix = an_object(settings, f"{path}.unique_id", {"prefix"}).get("prefix", same.get("prefix"))
            column |= {"prefix": a_text(prefix, f"{path}.unique_id.prefix")} if prefix is not None else {}
        elif kind == "relation":
            if same and not settings:
                return {**same, **column}
            an_object(settings, f"{path}.relation", {"data_source_id", "type", "single_property", "dual_property"})
            column["data_source"] = self.source(uuid_of(settings.get("data_source_id", MISSING), f"{path}.relation.data_source_id"))["id"]
            way = one_of(settings.get("type", "dual_property" if "dual_property" in settings else "single_property"), {"single_property", "dual_property"}, f"{path}.relation.type")
            if way == "dual_property":
                # Whoever adds the column makes the other side, once this one has its place.
                asked = an_object(settings.get(way, {}), f"{path}.relation.dual_property", {"synced_property_name", "synced_property_id"}).get("synced_property_name")
                column["synced"] = a_text(asked, f"{path}.relation.dual_property.synced_property_name") if asked is not None else ""
        else:
            an_object(settings, f"{path}.{kind}", set())
        return column

    def add_other_side(self, source: dict, name: str, column: dict) -> None:
        """The matching column of a new two-way relation, in the data source it points to."""
        target, database = self.sources[column["data_source"]]
        asked = column["synced"] or f"Related to {self.plain(source['name'])} ({name})"
        if asked in target["properties"]:
            raise failure(f"The data source {target['id']} already has a property named {asked}.")
        column["synced"] = self.new_key([known["id"] for known in target["properties"].values()])
        target["properties"][asked] = {"id": column["synced"], "type": "relation", "data_source": source["id"], "synced": column["id"]}
        self.touch(database)

    def drop_column(self, source: dict, name: str) -> None:
        """Take a column and its values away; the other side of a two-way relation becomes one-way."""
        column = source["properties"].pop(name)
        for row in self.state["pages"]:
            if row["parent"] == source["id"]:
                row["properties"].pop(name, None)
        if column.get("synced"):
            self.column_of(self.sources[column["data_source"]][0], column["synced"])[1].pop("synced")

    def converted(self, old: dict, new: dict, value: Any) -> Any:
        """A value after its column changed type or options; None when it cannot be read any more."""
        if old["type"] in CHOICES and new["type"] in CHOICES:
            kept = [option["name"] for one in (value if isinstance(value, list) else [value]) if (option := option_named(new, one))]
            return (kept or None) if new["type"] == "multi_select" else next(iter(kept), None)
        if old["type"] == new["type"]:
            return value if old.get("data_source") == new.get("data_source") else None
        words = value if isinstance(value, str) else self.plain(value) if old["type"] == "rich_text" else str(value) if old["type"] in ("number", "unique_id") else ", ".join(value) if old["type"] == "multi_select" else ""
        if new["type"] == "number":
            return float(words) if re.fullmatch(r"-?\d{1,15}\.\d{1,15}", words, re.ASCII) else int(words) if re.fullmatch(r"-?\d{1,15}", words, re.ASCII) else None
        return words or None if new["type"] in ("rich_text", "url", "email", "phone_number") else None

    def change_columns(self, source: dict, properties: Any) -> None:
        """update-data-source-properties."""
        for key, given in an_object(properties, "body.properties").items():
            path, found = f"body.properties.{key}", self.column_of(source, key)
            columns = source["properties"]
            if given is None:
                if found is None:
                    raise failure(f"{key} is not a property that exists.")
                if found[1]["type"] == "title":
                    raise failure("The title property cannot be removed or changed to another type, and no other property can become the title.")
                self.drop_column(source, found[0])
                continue
            an_object(given, path)
            name = a_text(given.get("name", found[0] if found else key), f"{path}.name")
            if name in columns and (found is None or name != found[0]):
                raise failure(f"There is already a property named {name}.")
            column = self.read_column(given, found and found[1], [known["id"] for known in columns.values()], path)
            if column["type"] == "title" and found is None:
                raise failure("A data source has exactly one title property.")
            if column["type"] == "unique_id" and any(known["type"] == "unique_id" and known["id"] != column["id"] for known in columns.values()):
                raise failure("A data source can have only one unique_id property.")
            rows = [row for row in self.state["pages"] if row["parent"] == source["id"]]
            if found is None:
                columns[name] = column
            else:
                old = found[1]
                same = old["type"] == column["type"] and old.get("data_source") == column.get("data_source") and ("synced" in old) == ("synced" in column)
                if same and "synced" in old:
                    column["synced"] = old["synced"]
                values = {row["id"]: self.converted(old, column, row["properties"][found[0]]) for row in rows if found[0] in row["properties"]}
                places = list(columns)
                if not same:
                    self.drop_column(source, found[0])
                source["properties"] = {name if place == found[0] else place: column if place == found[0] else columns[place] for place in places}
                for row in rows:
                    row["properties"].pop(found[0], None)
                    if column["type"] not in FILLED - {"unique_id"} and values.get(row["id"]) is not None and (same or column["type"] not in ("relation", "unique_id")):
                        row["properties"][name] = values[row["id"]]
            if column["type"] == "unique_id" and (found is None or found[1]["type"] != "unique_id"):
                for row in sorted(rows, key=lambda row: row["created"]):
                    self.number_row(row, source)
            if column.get("synced") is not None and (found is None or found[1].get("synced") != column["synced"]):
                self.add_other_side(source, name, column)

    # The tools: people and search.

    @tool("query", "user_id")
    def API_get_user(self, user_id):
        if not self.mentions("user", user_id):
            raise self.lost("user", user_id)
        return self.show_user(user_id)

    @tool("query")
    def API_get_users(self, start_cursor=MISSING, page_size=MISSING):
        return self.paged("user", [*self.state["users"], self.state["bot"]], lambda user: self.show_user(user["id"]), start_cursor, page_size, "query")

    @tool("query")
    def API_get_self(self):
        return self.show_user(self.state["bot"]["id"])

    @tool("body")
    def API_post_search(self, query="", sort=MISSING, filter=MISSING, start_cursor=MISSING, page_size=MISSING):
        words, wanted, backwards = searchable(expect(query, str, "body.query", "a string")).split(), None, True
        trashed = False
        words = [re.sub(r"^\W+|\W+$", "", word) for word in words if re.search(r"\w", word)] or words
        if sort is not MISSING:
            an_object(sort, "body.sort", {"direction", "timestamp"})
            one_of(sort.get("timestamp", MISSING), {"last_edited_time"}, "body.sort.timestamp")
            backwards = one_of(sort.get("direction", MISSING), {"ascending", "descending"}, "body.sort.direction") == "descending"
        if filter is not MISSING:
            an_object(filter, "body.filter", {"property", "value", "in_trash"})
            trashed = expect(filter.get("in_trash", False), bool, "body.filter.in_trash", "a boolean")
            if set(filter) != {"in_trash"}:
                one_of(filter.get("property", MISSING), {"object"}, "body.filter.property")
                wanted = one_of(filter.get("value", MISSING), {"page", "data_source"}, "body.filter.value")
        found = [(item, item["id"]) for item in self.state["pages"] if wanted != "data_source"]
        found += [(database, source["id"]) for source, database in self.sources.values() if wanted != "page"]
        found = [(item, identifier) for item, identifier in found if self.gone(self.at[item["id"]]) == trashed and all(word in searchable(self.plain(self.title(item))) for word in words)]
        # Of things edited at one time, the last in the data is the newest.
        found = sorted(found, key=lambda one: self.recency(one[0]))
        found = found[::-1] if backwards else found
        shown = [{"id": identifier, "source": identifier in self.sources} for _, identifier in found]
        return self.paged("page_or_data_source", shown, lambda one: self.show_source(one["id"]) if one["source"] else self.show_page(self.at[one["id"]].item), start_cursor, page_size, "body")

    # Pages.

    @tool("query", "page_id")
    def API_retrieve_a_page(self, page_id, filter_properties=MISSING):
        page = self.find("page", page_id).item
        return self.show_page(page, self.column_ids(self.sources.get(page["parent"], (None,))[0], filter_properties, "query.filter_properties"))

    @tool("query", "page_id")
    def API_retrieve_a_page_property(self, page_id, property_id, start_cursor=MISSING, page_size=MISSING):
        page = self.find("page", page_id).item
        source, key = self.sources.get(page["parent"], (None,))[0], expect(property_id, str, "path.property_id", "a string")
        found = self.column_of(source, key) if source else ("title", {"id": "title", "type": "title"}) if key == "title" else None
        if found is None:
            raise failure(f"Could not find property with name or id: {key}", "object_not_found", 404)
        name, column = found
        kind, head = column["type"], {"object": "property_item", "id": column["id"], "type": column["type"]}
        if kind not in ("title", "rich_text", "people", "relation"):
            return {**head, **self.show_value(page, name, column)}
        items = self.show_items(kind, self.held(page, name, column) if source else page["title"])
        listed = self.paged("property_item", items, lambda item: {**head, kind: item}, start_cursor, page_size, "query", [str(index) for index in range(len(items))])
        following = f"https://api.notion.com/v1/pages/{page_id}/properties/{column['id']}?start_cursor={listed['next_cursor']}" if listed["has_more"] else None
        return {**listed, "property_item": {"id": column["id"], "next_url": following, "type": kind, kind: {}}}

    @staticmethod
    def read_silence(notifications: Any) -> None:
        """Nobody is notified here, so how loud a change is changes nothing."""
        if notifications is not MISSING:
            one_of(an_object(notifications, "body.notifications", {"mode"}).get("mode", "default"), {"silent", "default"}, "body.notifications.mode")

    @tool("body")
    def API_post_page(self, parent, properties=MISSING, children=MISSING, markdown=MISSING, icon=None, cover=None, notifications=MISSING):
        self.read_silence(notifications)
        kind, where = self.read_parent(parent, ("page_id", "database_id", "data_source_id", "workspace"))
        if kind == "workspace":
            raise failure("Internal integrations aren't owned by a single user, so creating workspace-level private pages is not supported.")
        if properties is MISSING and markdown is MISSING:
            raise unfit("body.properties", "defined")
        if children is not MISSING and markdown is not MISSING:
            raise unfit("body.markdown", "not present when children is", markdown)
        properties = {} if properties is MISSING else properties
        look = ({"icon": read_icon(icon, "body.icon")} if icon is not None else {}) | ({"cover": self.read_cover(cover)} if cover is not None else {})
        blocks = [] if children is MISSING else self.read_blocks(children, "body.children", None, 0, [0])
        if kind == "page_id":
            source, holder = None, self.find("page", where)
        else:
            source = self.only_source(self.find("database", where).item) if kind == "database_id" else self.source(where)
            holder = self.at[self.sources[source["id"]][1]["id"]]
        self.editable(holder)
        items = [] if markdown is MISSING else self.parsed(expect(markdown, str, "body.markdown", "a string"))
        page: dict = {"id": self.new_id(), "parent": source["id"] if source else holder.item["id"], **look, "blocks": self.settled(blocks), **self.born()}
        if source:
            page["properties"], values = {}, self.read_row(source, properties)
        else:
            page["title"] = self.read_title(properties)
            if page["title"] is None:
                # working-with-markdown-content: the first heading is then the title.
                heading = next((item for item in items if item.block["type"] == "heading_1"), None)
                page["title"] = heading.block.get("text", "") if heading else ""
                items = [item for item in items if item is not heading]
        self.state["pages"].append(page)
        self.at[page["id"]] = Place("page", page, None, holder.item["id"], page)
        if source:
            self.number_row(page, source)
            self.put_row(page, source, values)
        else:
            holder.item["blocks"].append({"id": page["id"], "type": "child_page"})
        if items:
            self.rewrite(page, "\n".join(item.source for item in items), False)
        self.touch(holder.item, page)
        page.pop("editor")
        return self.show_page(page)

    @staticmethod
    def read_cover(cover: Any) -> str:
        an_object(cover, "body.cover", {"type", "external"})
        return read_icon({**cover, "external": cover.get("external", MISSING)}, "body.cover")

    @tool("body", "page_id")
    def API_patch_page(self, page_id, properties=MISSING, in_trash=MISSING, archived=MISSING, icon=MISSING, cover=MISSING, is_locked=MISSING, erase_content=MISSING, notifications=MISSING):
        self.read_silence(notifications)
        place = self.find("page", page_id)
        page, source = place.item, self.sources.get(place.item["parent"], (None,))[0]
        self.read_trashing(place, in_trash, archived)
        for name, given in (("is_locked", is_locked), ("erase_content", erase_content)):
            if given is not MISSING:
                expect(given, bool, f"body.{name}", "a boolean")
        for name, given in (("icon", icon), ("cover", cover)):
            if given is None:
                page.pop(name, None)
            elif given is not MISSING:
                page[name] = read_icon(given, "body.icon") if name == "icon" else self.read_cover(given)
        if properties is not MISSING:
            if source:
                self.put_row(page, source, self.read_row(source, properties))
            elif (title := self.read_title(properties)) is not None:
                page["title"] = title
        if is_locked is not MISSING:
            page["locked"] = is_locked
        if erase_content is True:
            for block in self.live(page["blocks"]):
                self.at[block["id"]].item["trashed"] = True
        self.touch(page)
        return self.show_page(page)

    def read_trashing(self, place: Place, in_trash: Any, archived: Any) -> None:
        """Move a page or a block to the trash or out of it, as in_trash and its older name archived say. Anything else that
        is in the trash stays as it is."""
        given = [expect(value, bool, f"body.{name}", "a boolean") for name, value in (("in_trash", in_trash), ("archived", archived)) if value is not MISSING]
        if len(set(given)) == 2:
            raise failure("body failed validation: body.in_trash and body.archived should be the same.")
        item = place.item
        if given == [] or not (item.get("trashed") and given[0] is False):
            self.editable(place)
        elif place.kind == "page" and place.up is None:
            raise failure("Restoring a page at the top of the workspace is not supported through the API. Restore it in Notion.")
        else:
            del item["trashed"]
            self.editable(place)
            if self.at[place.up].kind == "block" and not can_hold(self.at[place.up].item):
                raise failure(f"Block does not support children: {place.up} is no toggle any more.")
        if given and given[0]:
            item["trashed"] = True

    @tool("body", "page_id")
    def API_move_page(self, page_id, parent, missing_properties="add"):
        place = self.find("page", page_id)
        page = place.item
        kind, where = self.read_parent(parent, ("page_id", "data_source_id", "database_id", "workspace"))
        if kind in ("database_id", "workspace"):
            raise unfit("body.parent.type", '`"page_id"` or `"data_source_id"`', kind)
        one_of(missing_properties, {"add", "omit"}, "body.missing_properties")
        if kind == "page_id" and where in self.at and self.at[where].kind == "database":
            target: dict | None = self.only_source(self.at[where].item)
        else:
            target = self.source(where) if kind == "data_source_id" else None
        holder = self.at[self.sources[target["id"]][1]["id"]] if target else self.find("page", where)
        self.editable(place)
        self.editable(holder)
        if page_id in (one.item["id"] for one in (holder, *self.above(holder))):
            raise failure("A page cannot be moved into itself or a page inside it.")
        if page["parent"] == (target or holder.item)["id"]:
            return self.show_page(page)
        title, source = self.title(page), self.sources.get(page["parent"], (None,))[0]
        carried = self.carried(page, source, target, missing_properties == "add") if source and target else {}
        if source:
            self.put_row(page, source, {name: None for name, column in source["properties"].items() if column["type"] == "relation" and "synced" in column})
        self.detach(page)
        page["parent"] = (target or holder.item)["id"]
        page.pop("title", None)
        page.pop("properties", None)
        if target:
            page["properties"] = {}
            self.number_row(page, target)
            name = next(name for name, column in target["properties"].items() if column["type"] == "title")
            self.put_row(page, target, {**carried, name: title or None})
        else:
            page["title"] = title
            holder.item["blocks"].append({"id": page_id, "type": "child_page"})
        self.touch(holder.item, page)
        self.check_state()
        return self.show_page(page)

    def carried(self, page: dict, source: dict, target: dict, adds: bool) -> dict[str, Any]:
        """The values a row takes to another data source: into columns of the same name and type, and into copies of its own
        columns for those that are missing, when ``adds``."""
        found = {}
        for name, value in page["properties"].items():
            column, there = source["properties"][name], target["properties"].get(name)
            if column["type"] in ("title", "unique_id") or "synced" in column:
                continue
            if there is None and adds:
                there = target["properties"][name] = {**json.loads(json.dumps(column)), "id": self.new_key([known["id"] for known in target["properties"].values()])}
            if there is None or there["type"] != column["type"] or "synced" in there or there.get("data_source") != column.get("data_source"):
                continue
            if column["type"] in CHOICES:
                named = [option["name"] if (option := option_named(there, one)) else one for one in (value if isinstance(value, list) else [value])]
                if column["type"] == "status" and option_named(there, named[0]) is None:
                    continue
                value = named if isinstance(value, list) else named[0]
            if column["type"] == "relation":
                # It is no row of its old data source any more.
                value = [other for other in value if other != page["id"]]
            found[name] = value or None
        return found

    @tool("query", "page_id")
    def API_retrieve_page_markdown(self, page_id, include_transcript=False, markdown_version="v1"):
        one_of(markdown_version, {"v1"}, "query.markdown_version")
        place = self.find("block", page_id)
        if place.kind == "database":
            raise failure(f"{page_id} is a database, not a page.")
        return self.show_markdown(place)

    @tool("body", "page_id")
    def API_update_page_markdown(
        self, page_id, type, replace_content=MISSING, update_content=MISSING, insert_content=MISSING, replace_content_range=MISSING, markdown_version="v1", notifications=MISSING,
    ):
        self.read_silence(notifications)
        one_of(markdown_version, {"v1"}, "body.markdown_version")
        commands = {"replace_content": replace_content, "update_content": update_content, "insert_content": insert_content, "replace_content_range": replace_content_range}
        one_of(type, commands, "body.type")
        for name, given in commands.items():
            if name != type and given is not MISSING:
                raise unfit(f"body.{name}", "not present", given)
        path, command = f"body.{type}", commands[type]
        takes = {"replace_content": {"new_str"}, "update_content": {"content_updates"}, "insert_content": {"content", "after", "position"}, "replace_content_range": {"content", "content_range"}}[type]
        an_object(command, path, takes | (set() if type == "insert_content" else {"allow_deleting_content"}))
        allowed = expect(command.get("allow_deleting_content", False), bool, f"{path}.allow_deleting_content", "a boolean")
        place = self.at.get(page_id)
        if place and place.kind != "page":
            raise failure(f"{page_id} is a {place.kind}, not a page.")
        place = self.find("page", page_id)
        self.editable(place)
        markdown, missed = self.show_markdown(place)["markdown"], []
        if type == "replace_content":
            markdown = expect(command.get("new_str", MISSING), str, f"{path}.new_str", "a string")
        elif type == "update_content":
            markdown, missed = self.replaced(markdown, command.get("content_updates", MISSING), f"{path}.content_updates")
        else:
            content = expect(command.get("content", MISSING), str, f"{path}.content", "a string")
            if type == "replace_content_range":
                start, end = self.span(markdown, command.get("content_range", MISSING), f"{path}.content_range")
                markdown = markdown[:start] + content + markdown[end:]
            elif "after" in command:
                if "position" in command:
                    raise unfit(f"{path}.position", "not present when after is", command["position"])
                _, end = self.span(markdown, command["after"], f"{path}.after")
                at, level = self.line_after(self.live(place.item["blocks"]), markdown[:end].rstrip("\n").count("\n"))
                lines = markdown.split("\n")
                lines[at:at] = ["\t" * level + line for line in re.split(r"\r\n?|\n", content)]
                markdown = "\n".join(lines)
            else:
                position = an_object(command.get("position", {"type": "end"}), f"{path}.position", {"type"})
                first = one_of(position.get("type", MISSING), {"start", "end"}, f"{path}.position.type") == "start"
                markdown = "\n".join([content, markdown] if first else [markdown, content])
        self.rewrite(place.item, markdown, allowed)
        self.check_state()
        warnings = [{"code": "no_match", "message": f"old_str matched nothing on the page, so this edit was skipped: {text}"} for text in missed]
        return self.show_markdown(self.at[page_id]) | ({"warnings": warnings} if warnings else {})

    @staticmethod
    def replaced(markdown: str, updates: Any, path: str) -> tuple[str, list[str]]:
        """The markdown after some replacements, one after the other, and the texts that were not found."""
        missed, changed = [], False
        for index, update in enumerate(a_list(updates, path)):
            at = f"{path}[{index}]"
            an_object(update, at, {"old_str", "new_str", "replace_all_matches"})
            old, new = a_text(update.get("old_str", MISSING), f"{at}.old_str", 1_000_000), expect(update.get("new_str", MISSING), str, f"{at}.new_str", "a string")
            everywhere = expect(update.get("replace_all_matches", False), bool, f"{at}.replace_all_matches", "a boolean")
            count = markdown.count(old)
            if count > 1 and not everywhere:
                raise failure(f"{at}.old_str matches {count} places on the page. Give more of the text around it, or set replace_all_matches to true: {old}")
            if not count:
                missed.append(old)
                continue
            changed = changed or old != new
            markdown = markdown.replace(old, new)
        if missed and not changed:
            raise failure(f"No old_str matches the page's content. Fetch the page again and base old_str on its current text: {missed[0]}")
        return markdown, missed

    # Blocks.

    @tool("query", "block_id")
    def API_get_block_children(self, block_id, start_cursor=MISSING, page_size=MISSING):
        place = self.find("block", block_id)
        blocks = place.item.get("blocks" if place.kind == "page" else "children", [])
        return self.paged("block", self.live(blocks), lambda block: self.show_block(self.at[block["id"]]), start_cursor, page_size, "query")

    @tool("body", "block_id")
    def API_patch_block_children(self, block_id, children, after=MISSING, position=MISSING, notifications=MISSING):
        self.read_silence(notifications)
        place = self.find("block", block_id)
        self.editable(place)
        holder = None if place.kind == "page" else place.item.get("type", "child_database")
        if holder and (place.kind == "database" or not can_hold(place.item)):
            raise failure(f"Block does not support children: {block_id} is a {holder}.")
        blocks = self.read_blocks(children, "body.children", holder, 0, [0])

        def levels(some: list[dict]) -> int:
            return 1 + max(levels(block.get("children", [])) for block in some) if some else 0

        if next(level for level, one in enumerate([place, *self.above(place)]) if one.kind == "page") + levels(blocks) > DEEPEST:
            raise too_deep()
        if holder == "table" and any(len(row["cells"]) != place.item["table_width"] for row in blocks):
            raise failure(f"body failed validation: a row of this table should have {place.item['table_width']} cells.")
        siblings = place.item["blocks"] if place.kind == "page" else place.item.get("children", [])
        at = len(siblings)
        if after is not MISSING and position is not MISSING:
            raise unfit("body.position", "not present when after is", position)
        if position is not MISSING:
            an_object(position, "body.position", {"type", "after_block"})
            kind = one_of(position.get("type", MISSING), {"start", "end", "after_block"}, "body.position.type")
            at = 0 if kind == "start" else at
            if kind == "after_block":
                after = an_object(position.get("after_block", MISSING), "body.position.after_block", {"id"}).get("id", MISSING)
        if after is not MISSING:
            beside = uuid_of(after, "body.after")
            if beside not in [block["id"] for block in self.live(siblings)]:
                raise failure(f"Block to append children after is not a child of {block_id}: {beside}")
            at = 1 + next(index for index, block in enumerate(siblings) if block["id"] == beside)
        made = self.settled(blocks)
        siblings[at:at] = made
        if place.kind == "block" and siblings:
            place.item["children"] = siblings
        self.touch(place.item, *([place.page] if place.kind == "block" else []))
        self.check_state()
        return self.paged("block", made, lambda block: self.show_block(self.at[block["id"]]), MISSING, MISSING, "body")

    @tool("query", "block_id")
    def API_retrieve_a_block(self, block_id):
        return self.show_block(self.find("block", block_id))

    @tool("body", "block_id")
    def API_update_a_block(self, block_id, type=MISSING, archived=MISSING, in_trash=MISSING, **content):
        place = self.find("block", block_id)
        block, kind = place.item, place.item["type"] if place.kind == "block" else f"child_{place.kind}"
        if type is not MISSING and not isinstance(type, str):
            # Issue 271: what the connector's own schema asks for, the API refuses.
            raise unfit("body.type", "not present", type)
        if place.item.get("trashed") and False not in (archived, in_trash):
            raise self.lost("block", block_id)
        self.read_trashing(place, in_trash, archived)
        if content:
            if set(content) != {kind} or (type is not MISSING and type != kind):
                raise failure(f"body failed validation: body.{kind} should be defined, instead was `undefined`: the block {block_id} is a {kind}, and its type cannot be changed.")
            if place.kind != "block":
                raise failure(f"A {kind} block is changed with the endpoint for its {place.kind}, not as a block.")
            if kind == "link_preview":
                raise failure("A link_preview block cannot be updated.")
            changes = self.read_fields(kind, content[kind], f"body.{kind}", new=False)
            if "table_width" in changes and changes["table_width"] != block["table_width"]:
                raise failure("body failed validation: the table_width of a table cannot be changed.")
            if "cells" in changes and len(changes["cells"]) != len(block["cells"]):
                raise failure(f"body failed validation: body.table_row.cells.length should be `{len(block['cells'])}`, instead was `{len(changes['cells'])}`.")
            if changes.get("is_toggleable") is False and self.live(block.get("children", [])):
                raise failure("body failed validation: body.is_toggleable cannot be false while the heading has children.")
            changed = self.trimmed({**block, **changes})
            block.clear()
            block.update(changed)
        self.touch(block, place.page if place.kind == "block" else None)
        return self.show_block(self.at[block_id])

    @tool("query", "block_id")
    def API_delete_a_block(self, block_id):
        place = self.find("block", block_id)
        self.editable(place)
        place.item["trashed"] = True
        self.touch(place.item, place.page if place.kind == "block" else None)
        return self.show_block(place)

    # Databases.

    @tool("query", "database_id")
    def API_retrieve_a_database(self, database_id):
        return self.show_database(self.find("database", database_id).item)

    @tool("query", "data_source_id")
    def API_retrieve_a_data_source(self, data_source_id):
        self.source(data_source_id)
        return self.show_source(data_source_id)

    @tool("body", "data_source_id")
    def API_query_data_source(
        self, data_source_id, filter_properties=MISSING, filter=MISSING, sorts=MISSING, start_cursor=MISSING, page_size=MISSING, archived=MISSING, in_trash=MISSING,
    ):
        source = self.source(data_source_id)
        only = self.column_ids(source, filter_properties, "body.filter_properties")
        for name, given in (("archived", archived), ("in_trash", in_trash)):
            if given is not MISSING:
                expect(given, bool, f"body.{name}", "a boolean")
        trashed = True in (archived, in_trash)
        test = (lambda row: True) if filter is MISSING else self.matcher(source, filter, "body.filter")
        rows = [row for row in self.state["pages"] if row["parent"] == data_source_id and row.get("trashed", False) == trashed and test(row)]
        rows = self.sorted_rows(source, rows, [] if sorts is MISSING else sorts)
        return self.paged("page_or_data_source", rows, lambda row: self.show_page(row, only), start_cursor, page_size, "body")

    @tool("body", "data_source_id")
    def API_update_a_data_source(self, data_source_id, title=MISSING, description=MISSING, properties=MISSING):
        source = self.source(data_source_id)
        database = self.sources[data_source_id][1]
        self.editable(self.at[database["id"]])
        if title is not MISSING:
            source["name"] = self.read_text(title, "body.title")
        if description is not MISSING:
            source["description"] = self.read_text(description, "body.description")
        if properties is not MISSING:
            self.change_columns(source, properties)
        self.touch(database)
        self.check_state()
        return self.show_source(data_source_id)

    @tool("body")
    def API_create_a_data_source(self, parent, properties, title=MISSING):
        if isinstance(parent, dict) and "page_id" in parent:
            # Issue 218: what the connector's own schema asks for, the API refuses.
            raise failure("Invalid request URL.", "invalid_request_url")
        _, where = self.read_parent(parent, ("database_id",))
        place = self.find("database", where)
        self.editable(place)
        given = an_object(properties, "body.properties")
        if sum(isinstance(column, dict) and "title" in column for column in given.values()) != 1:
            raise failure("body failed validation: body.properties should have exactly one title property.")
        source: dict = {"id": self.new_id(), "name": "" if title is MISSING else self.read_text(title, "body.title"), "properties": {}}
        # Only the title may be a title, so it comes before the others, which change_columns adds.
        for name, column in given.items():
            if isinstance(column, dict) and "title" in column:
                source["properties"][name] = self.read_column(column, None, [], f"body.properties.{name}")
        place.item["data_sources"].append(source)
        self.sources[source["id"]] = (source, place.item)
        self.change_columns(source, {name: column for name, column in given.items() if name not in source["properties"]})
        self.touch(place.item)
        self.check_state()
        return self.show_source(source["id"])

    @tool("query", "data_source_id")
    def API_list_data_source_templates(self, data_source_id, start_cursor=MISSING, page_size=MISSING):
        self.source(data_source_id)
        listed = self.paged("template", [], dict, start_cursor, page_size, "query")
        return {"templates": listed["results"], "has_more": listed["has_more"], "next_cursor": listed["next_cursor"]}

    # Comments.

    @tool("query")
    def API_retrieve_a_comment(self, block_id, start_cursor=MISSING, page_size=MISSING):
        on = self.find("block", uuid_of(block_id, "query.block_id")).item["id"]
        found = sorted((comment for comment in self.state["comments"] if comment["on"] == on and not comment.get("resolved")), key=lambda comment: comment["created"])
        return self.paged("comment", found, self.show_comment, start_cursor, page_size, "query")

    # The real v2.7.0 fails here every time: it leaves out the Notion-Version header, and Notion answers 400 missing_version
    # (the repository's issue 328). This one comments, as Notion documents.
    @tool("body")
    def API_create_a_comment(self, rich_text, parent=MISSING, discussion_id=MISSING):
        if (parent is MISSING) == (discussion_id is MISSING):
            raise failure("body failed validation: exactly one of body.parent.page_id, body.parent.block_id or body.discussion_id should be defined.")
        if parent is MISSING:
            thread = uuid_of(discussion_id, "body.discussion_id")
            if (first := next((comment for comment in self.state["comments"] if comment["discussion"] == thread), None)) is None:
                raise self.lost("discussion", thread)
            on, resolved = first["on"], {"resolved": True} if first.get("resolved") else {}
        else:
            kind, on = self.read_parent(parent, ("page_id", "block_id"))
            thread, resolved = self.new_id(), {}
            if self.find(kind.removesuffix("_id"), on).kind == "database":
                raise failure(f"{on} is a database, which cannot have comments.")
        self.editable(self.at[on])
        text = self.read_text(rich_text, "body.rich_text")
        if not text:
            raise unfit("body.rich_text", "populated", rich_text)
        comment = {"id": self.new_id(), "discussion": thread, "on": on, "text": text, "by": self.state["bot"]["id"], "created": self.now, **resolved}
        self.state["comments"].append(comment)
        return self.show_comment(comment)
