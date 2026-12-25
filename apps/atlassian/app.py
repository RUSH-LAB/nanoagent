"""An Atlassian Cloud site, Jira and Confluence, through the connector mcp-atlassian.

The tools, their schemas (connector.json, read out of its source, which publishes no tools/list), their answers and
their messages are those of https://github.com/sooperset/mcp-atlassian at v0.24.11 (commit 3a264665, MIT, see LICENSE),
signed in to Jira and Confluence Cloud with an API token. 50 of its 98 tools are here. Left out are attachments,
watchers, changelogs, batches, versions and components to create, service desk, forms, SLAs, development information,
page views, restrictions, templates, and a page's diff, sections and copy. What a tool here takes but does not do is
refused by name: attachments, a content_file, wiki markup, heading anchors, a comment's visibility, the changelog,
JQL's WAS and CHANGED and the fields and functions that are not listed below.

As the connector does on Cloud: jira_search ignores start_at and pages by page_token, and so does jira_get_sprint_issues,
which takes none; a Confluence page names its authors by account id and a comment has none; a worklog's day is 24 hours and
its week 7 days, while an estimate's are 8 hours and 5 days; a name that nobody has in full finds the first person one
of whose names starts with it; confluence_move_page needs a target page.

What Jira and Confluence do themselves follows Atlassian's documentation:

  * support.atlassian.com/jira-software-cloud/docs/: jql-fields, jql-operators, jql-functions, jql-keywords (JQL: !=, NOT IN
    and !~ never match an empty field, a date without a time is its midnight, a week starts on Sunday) and
    search-for-issues-using-the-text-field (words of a text);
  * developer.atlassian.com/cloud/confluence/advanced-searching-using-cql, cql-fields, cql-functions (CQL is read from left to
    right, and does not begin with a negative clause);
  * developer.atlassian.com/cloud/jira/software/rest/, sprints: a sprint goes from future to active, with both its dates, to
    closed; of a closed one only the name and the goal change; an issue goes only into a sprint that is not closed;
  * developer.atlassian.com/cloud/confluence/rest/v2/, pages: a page made without a parent goes under the space's homepage.

Where neither documents anything, the choice made here is this:

  * without ORDER BY, issues come newest first, a board's by rank, and Confluence's results with those whose title
    matches first, then the last changed; empty fields sort last; ORDER BY Rank is the order of the data;
  * AND binds tighter than OR in JQL; the words of a text search are all required (the page says both that and the
    opposite), a few English stop words are passed over, a word's ending is cut by a small rule, accents and case do not
    count, and 1,250 is 1250; a reserved word need not be quoted;
  * a Jira text is given back as the Markdown it was written in (the real one passes through ADF and wiki markup);
  * Markdown becomes storage format as md2conf 0.6.1 (MIT) on Python-Markdown 3.11.3 (BSD) makes it, so that a list or a
    table right after a line of text is none, "1)" begins no list, and lists nest by four spaces; but footnotes, link
    references, admonitions, alerts, formulas and names of emoji stay text, and a task has no id. Storage
    format becomes Markdown by the common part of what markdownify does;
  * a field, or a value of one, that Jira does not have fails the call (the connector drops some and answers success), and
    a jira_update_issue whose status cannot be reached changes no field (the real one has by then);
  * jira_search_fields finds the fields whose id or name holds the keyword (the real one ranks all by likeness);
  * a subtask is in the sprints of its parent, in JQL and in what is shown of it, as in a company-managed project
    (inferred from Atlassian's issue JRACLOUD-81069); "Field[Dropdown]" is the field of that name and kind;
  * a sprint is not active before the day it starts, so that starting one early needs a new start date;
  * a worklog's "1.5h", "2h 30" and "1 hour" are refused, where the connector logs 5 hours, 2 hours and 1 minute;
  * a text holds no control character but a tab and the ends of lines;
  * everybody sees and changes everything, no project is archived, and every active person can be assigned; one sprint
    of a board is active;
  * a transition out of the Done category clears the resolution; time logged is taken off the remaining estimate, which is
    the original one until it is set;
  * a deleted page's children go to its parent; an excerpt is the first 300 characters; an inline comment leaves no
    mark in the page; a label's id is its name's checksum;
  * an error HTTP gives has Atlassian's words where they are known, else a plain sentence.

The data is one JSON object, checked against DATA below. People are named by account id; a status, type, priority,
resolution, link type, component and version by its name. Every time is ISO 8601 with its offset, none after the run's
start. The order of ``issues`` is their rank, of ``priorities`` from the highest, of ``pages`` that of the pages under one
parent. A project's ``transitions`` are its workflow: ``from`` the statuses it leaves (any, when absent), ``resolution`` the
one it sets, ``screen`` the fields it takes, ``required`` those it asks for. A link's ``inward`` issue does the type's outward
description to its ``outward`` one: with Blocks, inward blocks outward, as in Jira's API. Jira's texts are Markdown,
Confluence's bodies storage format; the last of a page's ``versions`` is the page. Estimates and time spent are in
seconds. The calls leave all of it in the same form; a field that is emptied goes away.
"""

import base64
import binascii
import functools
import html
import json
import re
import unicodedata
import zlib
from collections import Counter
from collections.abc import Callable, Iterable
from operator import ge, gt, le, lt
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from urllib.parse import parse_qs, quote, urlsplit
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from apps import App, ToolError, problem

Record = dict[str, Any]

# Jira's name for the field an issue's sprints are in, and Cloud's usual id of it.
SPRINT = "customfield_10020"
# Jira's fields: id, name, type, and the names JQL knows it by.
SYSTEM_FIELDS = (
    ("summary", "Summary", "string", ("summary",)),
    ("description", "Description", "string", ("description",)),
    ("issuetype", "Issue Type", "issuetype", ("issuetype", "type")),
    ("status", "Status", "status", ("status",)),
    ("priority", "Priority", "priority", ("priority",)),
    ("resolution", "Resolution", "resolution", ("resolution",)),
    ("assignee", "Assignee", "user", ("assignee",)),
    ("reporter", "Reporter", "user", ("reporter",)),
    ("labels", "Labels", "array", ("labels",)),
    ("components", "Components", "array", ("component",)),
    ("fixVersions", "Fix versions", "array", ("fixVersion",)),
    ("versions", "Affects versions", "array", ("affectedVersion",)),
    ("duedate", "Due date", "date", ("due", "duedate")),
    ("parent", "Parent", "issuelink", ("parent",)),
    ("timetracking", "Time tracking", "timetracking", ()),
    ("project", "Project", "project", ("project",)),
    ("created", "Created", "datetime", ("created", "createdDate")),
    ("updated", "Updated", "datetime", ("updated", "updatedDate")),
    ("resolutiondate", "Resolved", "datetime", ("resolutiondate", "resolved")),
    ("comment", "Comment", "comments-page", ("comment",)),
    ("worklog", "Log Work", "array", ()),
    ("issuelinks", "Linked Issues", "array", ()),
    ("subtasks", "Sub-tasks", "array", ()),
    (SPRINT, "Sprint", "array", ("cf[10020]", "Sprint")),
)
ITEMS = {"labels": "string", "components": "component", "fixVersions": "version", "versions": "version", SPRINT: "json"}
# The types a site's own fields have here, and Jira's schema of each.
CUSTOM = {
    "number": {"type": "number", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:float"},
    "text": {"type": "string", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:textfield"},
    "paragraph": {"type": "string", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:textarea"},
    "date": {"type": "date", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:datepicker"},
    "option": {"type": "option", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:select"},
    "options": {"type": "array", "items": "option", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:multiselect"},
    "user": {"type": "user", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:userpicker"},
    "labels": {"type": "array", "items": "string", "custom": "com.atlassian.jira.plugin.system.customfieldtypes:labels"},
}
# A status category: its id, key and color.
CATEGORIES = {"To Do": ("2", "new", "blue-gray"), "In Progress": ("4", "indeterminate", "yellow"), "Done": ("3", "done", "green")}
DEFAULT_FIELDS = "assignee,created,description,issuetype,labels,priority,reporter,status,summary,updated,versions".split(",")
# What the connector takes for the link to an epic, which on Cloud is the parent.
EPIC_LINKS = ("epickey", "epic_link", "epiclink", "epic link")
TABLE_WIDTHS = {"full-width": "1800", "wide": "960", "default": "760"}
# The arguments that hold an id the connector takes as a number too.
NUMBER_IDS = {("confluence_get_page", "page_id"), ("confluence_create_page", "parent_id"), ("confluence_update_page", "parent_id")}


def record(required: Record, optional: Record | None = None) -> Record:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


def listed(item: Record) -> Record:
    return {"type": "array", "items": item}


TEXT, NUMBER, FLAG = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
TEXTS = listed(TEXT)
COMMENT = {"id": TEXT, "author": TEXT, "body": TEXT, "created": TEXT}
DATA = record(
    {
        "site": TEXT, "time_zone": TEXT, "me": TEXT,
        "users": listed(record({"id": TEXT, "name": TEXT, "email": TEXT}, {"active": FLAG})),
    },
    {
        "issue_types": listed(record({"id": TEXT, "name": TEXT, "level": {"type": "integer", "enum": [-1, 0, 1]}}, {"description": TEXT})),
        "statuses": listed(record({"id": TEXT, "name": TEXT, "category": {"type": "string", "enum": list(CATEGORIES)}})),
        "priorities": listed(record({"id": TEXT, "name": TEXT})),
        "default_priority": TEXT,
        "resolutions": listed(record({"id": TEXT, "name": TEXT})),
        "link_types": listed(record({"id": TEXT, "name": TEXT, "inward": TEXT, "outward": TEXT})),
        "fields": listed(record({"id": TEXT, "name": TEXT, "type": {"type": "string", "enum": list(CUSTOM)}}, {"options": TEXTS, "required": FLAG})),
        "projects": listed(record(
            {"id": TEXT, "key": TEXT, "name": TEXT, "lead": TEXT, "issue_types": TEXTS, "initial_status": TEXT,
             "transitions": listed(record({"id": TEXT, "name": TEXT, "to": TEXT}, {"from": TEXTS, "resolution": TEXT, "screen": TEXTS, "required": TEXTS}))},
            {"description": TEXT, "category": TEXT, "last_number": NUMBER,
             "components": listed(record({"id": TEXT, "name": TEXT}, {"description": TEXT, "lead": TEXT})),
             "versions": listed(record({"id": TEXT, "name": TEXT, "released": FLAG}, {"archived": FLAG, "description": TEXT, "start_date": TEXT, "release_date": TEXT}))},
        )),
        "boards": listed(record({"id": TEXT, "name": TEXT, "type": {"type": "string", "enum": ["scrum", "kanban"]}, "project": TEXT})),
        "sprints": listed(record({"id": TEXT, "board": TEXT, "name": TEXT, "state": {"type": "string", "enum": ["future", "active", "closed"]}}, {"goal": TEXT, "start": TEXT, "end": TEXT, "completed": TEXT})),
        "issues": listed(record(
            {"id": TEXT, "key": TEXT, "type": TEXT, "summary": TEXT, "status": TEXT, "priority": TEXT, "reporter": TEXT, "created": TEXT, "updated": TEXT},
            {"creator": TEXT, "description": TEXT, "assignee": TEXT, "labels": TEXTS, "components": TEXTS, "versions": TEXTS, "fix_versions": TEXTS,
             "due": TEXT, "parent": TEXT, "resolution": TEXT, "resolved": TEXT, "original_estimate": NUMBER, "remaining_estimate": NUMBER, "sprints": TEXTS,
             "custom": {"type": "object", "additionalProperties": {}},
             "comments": listed(record(COMMENT | {"updated": TEXT})),
             "worklogs": listed(record({"id": TEXT, "author": TEXT, "seconds": NUMBER, "started": TEXT, "created": TEXT}, {"comment": TEXT})),
             "remote_links": listed(record({"id": TEXT, "url": TEXT, "title": TEXT}, {"summary": TEXT, "relationship": TEXT, "icon": TEXT}))},
        )),
        "links": listed(record({"id": TEXT, "type": TEXT, "inward": TEXT, "outward": TEXT})),
        "spaces": listed(record({"id": TEXT, "key": TEXT, "name": TEXT}, {"homepage": TEXT})),
        "pages": listed(record(
            {"id": TEXT, "space": TEXT, "title": TEXT, "author": TEXT, "created": TEXT,
             "versions": listed(record({"number": NUMBER, "title": TEXT, "body": TEXT, "author": TEXT, "created": TEXT}, {"message": TEXT}))},
            {"parent": TEXT, "labels": TEXTS, "emoji": TEXT, "width": {"type": "string", "enum": ["full-width", "max", "default"]}, "subtype": {"type": "string", "enum": ["live"]},
             "comments": listed(record(COMMENT, {"parent": TEXT, "selection": TEXT, "resolved": FLAG}))},
        )),
    },
)
# The lists whose records have an id that no other of their kind has.
WITH_IDS = ("issue_types", "statuses", "priorities", "resolutions", "link_types", "fields", "projects", "boards", "sprints", "issues", "links", "spaces", "pages")


class Fault(Exception):
    """A failure, in the words the connector gives after "Error calling tool '...': "."""


def tool(act: Callable[..., str]) -> Callable[..., str]:
    """The method of a tool: a Fault in it fails the call in FastMCP's words."""

    @functools.wraps(act)
    def call(app: App, **arguments: Any) -> str:
        try:
            return act(app, **arguments)
        except Fault as fault:
            raise ToolError(f"Error calling tool '{act.__name__.split('_', 1)[1]}': {fault}") from fault

    return call


def answer(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


def failed(value: Any) -> ToolError:
    """A failure the connector answers with as an ordinary result."""
    return ToolError(answer(value), flagged=False)


def unsupported(what: str) -> Fault:
    return Fault(f"{what} is not supported by this simulated site")


def put(target: Record, key: str, value: Any) -> None:
    """Sets ``key``, or takes it away when ``value`` is empty."""
    if value is None or value == "" or value == []:
        target.pop(key, None)
    else:
        target[key] = value


def fold(text: str) -> str:
    """``text`` without case or accents, for comparing names and words."""
    plain = "".join(letter for letter in unicodedata.normalize("NFKD", text) if not unicodedata.combining(letter))
    return unicodedata.normalize("NFC", plain).casefold().strip()


def split(text: str | None) -> list[str]:
    return [part.strip() for part in (text or "").split(",") if part.strip()]


def when(text: str) -> datetime:
    return datetime.fromisoformat(text).astimezone(UTC)


def loaded(text: str, name: str) -> Any:
    """The JSON an argument holds, all of it text that can be written."""

    def constant(word: str) -> None:
        raise ValueError(f"{word} is not JSON")

    try:
        value = json.loads(text, parse_constant=constant)
        found = problem({}, value, name, {}) or (f"{name}: a text holds a control character" if has_controls(value) else None)
    except (ValueError, RecursionError) as error:
        raise Fault(f"{name} is not valid JSON: {error}") from error
    if found:
        raise Fault(found)
    return value


def parsed_object(text: str | None, name: str) -> Record:
    value = loaded(text, name) if text and text.strip() else {}
    if not isinstance(value, dict):
        raise Fault(f"{name} must be a JSON object.")
    return value


# Durations. Jira's own are of 8-hour days and 5-day weeks.
UNITS = {"w": 5 * 8 * 3600, "d": 8 * 3600, "h": 3600, "m": 60}


def duration(value: Any, name: str) -> int:
    """The seconds of an estimate: "2d 4h", or a number of minutes."""
    text = value.strip() if isinstance(value, str) else ""
    if re.fullmatch(r"[0-9]{1,9}", text):
        return int(text) * 60
    if not re.fullmatch(r"([0-9]{1,6}(\.[0-9]{1,2})?\s*[wdhm]\s*)+", text):
        raise Fault(f"{name}: '{value}' is not a valid time tracking value, such as 2d 4h 30m")
    return round(sum(float(number) * UNITS[unit] for number, unit in re.findall(r"([0-9.]+)\s*([wdhm])", text)))


def spelled(seconds: int) -> str:
    """Seconds as Jira shows them: 1d 2h. A part of a minute is not shown."""
    parts = []
    for unit, length in UNITS.items():
        count, seconds = divmod(seconds, length)
        parts += [f"{count}{unit}"] if count else []
    return " ".join(parts) or "0m"


# Words, as JQL's and CQL's ~ see them.
STOP = frozenset("a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with".split())
WORD = re.compile(r"[0-9]+(?:[.,][0-9]+)+|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]|[^\W\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+")


def stem(word: str) -> str:
    if len(word) < 4 or not word.isalpha():
        return word
    if word.endswith("ies"):
        word = word[:-3] + "y"
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    for ending in ("ing", "ed"):
        root = word.removesuffix(ending)
        if root != word and len(root) >= 3 and re.search("[aeiouy]", root) and not word.endswith("eed"):
            word = root[:-1] if root[-1] == root[-2] and root[-1] not in "lsz" else root
            break
    return word.removesuffix("e") if len(word) > 3 else word


@functools.lru_cache(maxsize=None)
def words(text: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The words of ``text`` but the stop words, as they are and by their stems."""
    found = tuple(word.replace(",", "") for word in WORD.findall(fold(text)) if word not in STOP)
    return found, tuple(stem(word) for word in found)


Test = Callable[[str], bool]


def text_query(query: str, field: str) -> Test:
    """What a text must hold to match ``query``, by Jira's syntax for text fields."""
    if query.lstrip().startswith("("):
        raise Fault(f"The text query '{query}' for field '{field}' is not allowed to start with character '('.")
    parts = re.findall(r'[+-]?"[^"]*"|&&|\|\||[()!]|[^\s"()!]+|"', query)
    if '"' in parts:
        raise Fault(f"Unable to parse the text '{query}' for field '{field}': a quotation mark is not closed.")
    place = 0

    def term(part: str) -> Test | None:
        phrase = part.startswith('"')
        part = part.strip('"') if phrase else re.sub(r"[~^][0-9.]*$", "", part)
        if not phrase and part[:1] in ("*", "?"):
            raise Fault(f"The text query '{query}' for field '{field}' is not allowed to start with character '{part[0]}'.")
        if not phrase and re.search(r"[*?].*\w", part):
            raise unsupported(f"A wildcard inside a word ('{part}')")
        plain, stems = words(part)
        if not plain:
            return None
        size, open_ended = len(plain), not phrase and part.endswith(("*", "?"))

        def test(text: str) -> bool:
            exact, stemmed = words(text)
            for start in range(len(exact) - size + 1):
                if stemmed[start:start + size] == stems or (open_ended and exact[start:start + size - 1] == plain[:-1] and exact[start + size - 1].startswith(plain[-1])):
                    return True
            return False

        return test

    def either(depth: int) -> Test | None:
        nonlocal place
        options = [every(depth)]
        while place < len(parts) and parts[place] in ("OR", "||"):
            place += 1
            options.append(every(depth))
        tests = [option for option in options if option]
        return (lambda text: any(test(text) for test in tests)) if tests else None

    def every(depth: int) -> Test | None:
        nonlocal place
        must, may, never = [], [], []
        joined = False
        while place < len(parts) and parts[place] not in ("OR", "||", ")"):
            part, target = parts[place], may
            place += 1
            if part in ("AND", "&&"):
                joined = True
                continue
            while part in ("NOT", "!"):
                target = must if target is never else never
                if place == len(parts):
                    raise Fault(f"Unable to parse the text '{query}' for field '{field}'.")
                part, place = parts[place], place + 1
            if part == "(":
                if depth > 50:
                    raise Fault(f"The text query for field '{field}' is nested too deeply.")
                test = either(depth + 1)
                if place == len(parts):
                    raise Fault(f"Unable to parse the text '{query}' for field '{field}': a parenthesis is not closed.")
                place += 1
            elif part in (")", "OR", "||", "AND", "&&"):
                raise Fault(f"Unable to parse the text '{query}' for field '{field}'.")
            else:
                if part[0] in "+-" and len(part) > 1:
                    target, part = (must if part[0] == "+" else never), part[1:]
                test = term(part)
            if test:
                target.append(test)
        # A required word leaves the others optional, unless AND joins them.
        if not must or joined:
            must, may = must + may, []
        if not must:
            return (lambda text: False) if never else None
        return lambda text: all(test(text) for test in must) and not any(test(text) for test in never)

    found = either(0)
    if place < len(parts):
        raise Fault(f"Unable to parse the text '{query}' for field '{field}': a parenthesis is not opened.")
    return found or (lambda text: False)


# Confluence's storage format: XHTML with the namespaces ac and ri.
AC, RI = "{ac}", "{ri}"
BLOCKS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "table", "tr", "td", "th", "blockquote", "pre", "div", "hr", "br", AC + "task", AC + "structured-macro"}
NOT_TEXT = {AC + "parameter", AC + "task-id", AC + "task-uuid", AC + "task-status"}


@functools.lru_cache(maxsize=None)
def storage(body: str) -> ElementTree.Element:
    """The tree of a body in storage format: a Fault when it is not well-formed."""

    def character(found: re.Match[str]) -> str:
        name = found.group(1)
        return found.group() if not name or name in ("lt", "gt", "amp", "quot", "apos") else html.unescape(found.group())

    text = re.sub(r"<!\[CDATA\[.*?\]\]>|&(\w+);", character, body, flags=re.DOTALL)
    try:
        tree = ElementTree.fromstring(f'<body xmlns:ac="ac" xmlns:ri="ri">{text}</body>')
    except (ElementTree.ParseError, ValueError) as error:
        raise Fault(f"Error parsing xhtml: {error}") from error
    row, depth = [tree], 0
    while row := [child for node in row for child in node]:
        depth += 1
        if depth > 100:
            raise Fault("Error parsing xhtml: it is nested more than 100 levels deep")
    return tree


@functools.lru_cache(maxsize=None)
def plain(body: str) -> str:
    """The text of a body in storage format, a line for each block."""

    def text(node: ElementTree.Element) -> str:
        inner = "" if node.tag in NOT_TEXT else (node.text or "") + "".join(text(child) + (child.tail or "") for child in node)
        return f"\n{inner}\n" if node.tag in BLOCKS else inner

    return re.sub(r"\s*\n\s*", "\n", text(storage(body))).strip()


def markdown(body: str, names: dict[str, str], page: str | None) -> str:
    """A body in storage format as the connector gives it in Markdown. ``names`` are people's, by account id; ``page``
    is where its attachments' links point."""
    kept: list[str] = []

    def aside(text: str) -> str:
        """Code, which nothing after may change, under a character that XML cannot hold."""
        kept.append(text)
        return f"\0{len(kept) - 1}\0"

    def fence(code: str, language: str) -> str:
        ticks = "`" * max(3, 1 + max(map(len, re.findall("`+", code)), default=0))
        return "\n\n" + aside(f"{ticks}{language}\n{code}{'' if code.endswith(chr(10)) else chr(10)}{ticks}") + "\n\n"

    def escape(text: str | None) -> str:
        return re.sub(r"([*_])", r"\\\1", re.sub(r"[ \t\r\n]+", " ", text or ""))

    def inside(node: ElementTree.Element, lists: int = 0) -> str:
        return escape(node.text) + "".join(render(child, lists) + escape(child.tail) for child in node)

    def parameter(node: ElementTree.Element, name: str) -> str:
        return next(("".join(child.itertext()).strip() for child in node if child.tag == AC + "parameter" and child.get(AC + "name") == name), "")

    def marked(text: str, mark: str) -> str:
        """The mark goes around the words, not the spaces beside them."""
        words = text.strip()
        return text if not words else f"{' ' if text[0].isspace() else ''}{mark}{words}{mark}{' ' if text[-1].isspace() else ''}"

    def table(node: ElementTree.Element) -> str:
        rows = [row for row in node.iter("tr")]
        lines = []
        for number, row in enumerate(rows):
            cells = [re.sub(r"\s*\n\s*", " ", inside(cell).strip()).replace("|", "\\|") for cell in row if cell.tag in ("td", "th")]
            rule = "| " + " | ".join(["---"] * len(cells)) + " |"
            if not number and any(cell.tag == "td" for cell in row):
                lines += ["| " + " | ".join([""] * len(cells)) + " |", rule]
                lines.append("| " + " | ".join(cells) + " |")
            else:
                lines += ["| " + " | ".join(cells) + " |"] + ([rule] if not number else [])
        return "\n\n" + "\n".join(lines) + "\n\n"

    def listing(node: ElementTree.Element, lists: int) -> str:
        lines = []
        items = [child for child in node if child.tag in ("li", AC + "task")]
        for number, item in enumerate(items):
            start = node.get("start") or ""
            mark = f"{(int(start) if re.fullmatch('[0-9]{1,9}', start) else 1) + number}. " if node.tag == "ol" else f"{'*+-'[lists % 3]} "
            if item.tag == AC + "task":
                body = item.find(AC + "task-body")
                state = "".join(item.find(AC + "task-status").itertext()).strip() if item.find(AC + "task-status") is not None else ""
                text = f"[{'x' if state == 'complete' else ' '}] " + (inside(body, lists + 1) if body is not None else "").strip()
            else:
                text = inside(item, lists + 1).strip()
            lines.append(mark + re.sub(r"\n(?=[^\n])", "\n" + " " * len(mark), re.sub(r"\n{3,}", "\n\n", text)))
        text = "\n".join(lines)
        return f"\n{text}\n" if lists else f"\n\n{text}\n\n"

    def macro(node: ElementTree.Element, lists: int) -> str:
        name, title = (node.get(AC + "name") or "").lower(), parameter(node, "title")
        code, rich = node.find(AC + "plain-text-body"), node.find(AC + "rich-text-body")
        if name in ("code", "noformat") and code is not None:
            return fence("".join(code.itertext()), parameter(node, "language"))
        if name == "status":
            return f"[{title or 'status'}]"
        if name == "profile":
            person = next((user.get(RI + "account-id") for user in node.iter(RI + "user")), None)
            return f"@{names[person]}" if person in names else f"[User Profile: {person or 'unknown_user'}]"
        content = "".join(code.itertext()).strip() if code is not None else inside(rich, lists) if rich is not None else ""
        if not title and not content.strip():
            if name == "jira" and parameter(node, "key"):
                return f"[{parameter(node, 'key')}]"
            told = next(filter(None, (parameter(node, key) for key in ("key", "jqlQuery", "jql", "url"))), "")
            told = told or next(filter(None, (part.get(f"{RI}{key}") for part in node.iter() for key in ("content-title", "filename", "value", "space-key"))), "")
            return f"[{name}: {told}]" if told else f"[{name} macro]"
        content = (f"\n\n**{title}**\n\n" if title else "") + content
        if name in ("panel", "info", "note", "warning", "tip"):
            return quoted(content)
        return f"\n\n{content}\n\n"

    def quoted(text: str) -> str:
        text = re.sub(r"\n{3,}", "\n\n", text.strip())
        return "\n\n" + "\n".join(f"> {line}".rstrip() for line in text.split("\n")) + "\n\n"

    def render(node: ElementTree.Element, lists: int) -> str:
        tag = node.tag
        if tag in NOT_TEXT:
            return ""
        if tag == "br":
            return "  \n"
        if tag == "hr":
            return "\n\n---\n\n"
        if tag == "code":
            text = "".join(node.itertext())
            ticks = "`" * (1 + max(map(len, re.findall("`+", text)), default=0))
            return aside(f"{ticks} {text} {ticks}" if ticks != "`" else f"`{text}`") if text else ""
        if tag == "pre":
            return fence("".join(node.itertext()), "")
        if tag == "table":
            return table(node)
        if tag in ("ul", "ol", AC + "task-list"):
            return listing(node, lists)
        if tag == AC + "structured-macro":
            return macro(node, lists)
        if tag == "time" and not "".join(node.itertext()).strip():
            return node.get("datetime") or ""
        if tag == AC + "image":
            source = next((part for part in node.iter() if part.tag in (RI + "attachment", RI + "url")), None)
            if source is None:
                return "[unsupported image]"
            name = source.get(RI + "filename") or source.get(RI + "value") or ""
            link = f"{page}/{quote(name, safe='')}" if source.tag == RI + "attachment" and page else name
            return f"![{node.get(AC + 'alt') or name.rsplit('/', 1)[-1]}]({link})"
        if tag == AC + "link" and (person := next((user.get(RI + "account-id") for user in node.iter(RI + "user")), None)):
            return f"@{names[person]}" if person in names else f"@user_{person}"
        text = inside(node, lists)
        if tag in ("strong", "b"):
            return marked(text, "**")
        if tag in ("em", "i"):
            return marked(text, "*")
        if tag in ("del", "s"):
            return marked(text, "~~")
        if tag == "a" and node.get("href") and text.strip():
            link, words = node.get("href"), text.strip()
            title = f' "{node.get("title")}"' if node.get("title") else ""
            return f"<{link}>" if "".join(node.itertext()).strip() == link and not title else f"[{words}]({link}{title})"
        if tag in ("h1", "h2") and text.strip():
            words = re.sub(r"\s+", " ", text.strip())
            return f"\n\n{words}\n{('=' if tag == 'h1' else '-') * len(words)}\n\n"
        if tag in ("h3", "h4", "h5", "h6"):
            return f"\n\n{'#' * int(tag[1])} " + re.sub(r"\s+", " ", text.strip()) + "\n\n"
        if tag == "blockquote":
            return quoted(text)
        return f"\n\n{text.strip()}\n\n" if tag in ("p", "div") else text

    text = re.sub(r"\n{3,}", "\n\n", re.sub(r"(?<! ) \n", "\n", inside(storage(body)))).strip()

    def restored(found: re.Match[str]) -> str:
        """Code in a list or a quote is as far in as its first line."""
        code = kept[int(found.group(1))]
        if "\n" in code:
            code = code.replace("\n", "\n" + re.sub(r"[^\s>]", " ", text[text.rfind("\n", 0, found.start()) + 1:found.start()]))
        return code

    return re.sub("\0([0-9]+)\0", restored, text)


INLINE = re.compile(
    r"""\\(?P<escaped>[\\`*_{}\[\]()#+\-.!|~^=>])
    |(?P<ticks>`{1,20})(?=`{0,20}[^`])(?P<code>.{1,2000}?)(?<!`)(?P=ticks)(?!`)
    |(?P<break>[ ][ ]\n)
    |!\[(?P<alt>[^\]\n]{0,1000})\]\([ ]*<?(?P<source>[^()\s<>]{1,2000}(?:\([^()\s]{0,1000}\)[^()\s]{0,1000})?)>?(?:\s+"[^"\n]{0,1000}")?[ ]*\)
    |\[(?P<words>(?:[^\[\]]|\[[^\[\]]{0,1000}\]){1,1000})\]\([ ]*<?(?P<link>[^()\s<>]{1,2000}(?:\([^()\s]{0,1000}\)[^()\s]{0,1000})?)>?(?:\s+"[^"\n]{0,1000}")?[ ]*\)
    |<(?P<auto>https?://[^\s<>]{1,2000})>
    |(?P<tag></?[a-zA-Z][^<>@\s]{0,100}(?:\s[^<>]{0,2000})?>|<!--.{0,2000}?-->)
    |(?<![^\s*_~^\[('"])(?P<address>(?:https?://|www\.)\w[^\s<]{0,2000})
    |(?<![-/+@\w.])(?P<mail>[-+\w][-+\w.]{0,100}@[-\w]{1,100}(?:\.[-\w]{1,100}){1,10})(?![-@])
    |\*\*(?P<strong>(?=\S).{1,1000}?(?<=\S))\*\*(?!\*)
    |(?<!\w)__(?P<strong_>(?=\S).{1,1000}?(?<=\S))__(?!\w)
    |\*(?P<em>(?=[^\s*]).{0,1000}?[^\s*])\*(?!\*)
    |(?<!\w)_(?P<em_>(?=[^\s_]).{0,1000}?[^\s_])_(?!\w)
    |~~(?P<del>(?=\S).{1,1000}?(?<=\S))~~
    |\^\^(?P<u>(?=\S).{1,1000}?(?<=\S))\^\^
    |==(?P<mark>(?=\S).{1,1000}?(?<=\S))==
    |~(?P<sub>[^\s~]{1,1000})~
    |\^(?P<sup>[^\s^]{1,1000})\^""",
    re.VERBOSE | re.DOTALL,
)
TAGS = {"strong": "strong", "strong_": "strong", "em": "em", "em_": "em", "del": "del", "u": "u", "mark": "mark", "sub": "sub", "sup": "sup"}
FENCE = re.compile(r"(`{3,}|~{3,})(?:[ \t]*\.?([\w#.+-]+)(?=[ \t]|$))?(?:[ \t]+(?:title|linenums|hl_lines)(?:=(?:\"[^\"]*\"|'[^']*'))?)*[ \t]*")
RULE = re.compile(r"^ {0,3}(?:(?>(?:- {0,2}){3,})|(?>(?:_ {0,2}){3,})|(?>(?:\* {0,2}){3,})) *$", re.MULTILINE)
# How an item of a list begins, by the list's tag.
ITEMS = {"ol": re.compile(r" {0,3}([0-9]+)\. +(.*)"), "ul": re.compile(r" {0,3}([*+-]) +(.*)")}
NESTED = re.compile(r" {4,7}(?:[0-9]+\.|[*+-]) ")
HTML_BLOCK = re.compile(r"\s{0,3}</?(address|article|aside|blockquote|center|details|div|dl|fieldset|figure|footer|form|h[1-6]|header|hr|main|nav|ol|p|pre|section|table|ul)\b", re.IGNORECASE)
# What md2conf leaves outside of the paragraphs it makes in an item or a cell.
APART = {"div", "li", "ol", "p", "x-code", "td", "th", "ul"}
LANGUAGES = {"python": "py", "javascript": "js", "csharp": "c#", "erlang": "erl", "c++": "cpp"}
KNOWN_LANGUAGES = frozenset(
    "abap actionscript3 ada applescript arduino autoit bash c c# clojure coffeescript coldfusion cpp css cuda d dart delphi diff dockerfile elixir erl fortran foxpro gherkin go graphql groovy handlebars haskell haxe hcl "
    "html java javafx js json jsx julia kotlin livescript lua mathematica matlab objectivec objectivej ocaml octave pascal perl php powershell prolog protobuf puppet py qml r racket rst ruby rust sass scala scheme shell "
    "smalltalk splunk sql standardml swift tcl tex toml tsx typescript vala vb verilog vhdl xml xquery yaml".split()
)


def cells_of(line: str) -> list[str]:
    """The cells of a row: a | in code or after a backslash divides none."""
    line = line.strip(" ").removeprefix("|")
    marks = [(found.group(), found.start()) for found in re.finditer(r"\\\\|\\`+|`+|\\\||\|", line)]
    ticks = [(len(mark.lstrip("\\")), place) for mark, place in marks if "`" in mark]
    bars, inside, at = [place for mark, place in marks if mark == "|"], [], 0
    last: dict[int, list[int]] = {}
    for number, (size, _) in enumerate(ticks):
        last.setdefault(size, []).append(number)
    while at < len(ticks):
        size, place = ticks[at]
        size -= line[place] == "\\"
        end = next((number for number in last.get(size, ()) if number > at), None) if size else None
        if end is not None:
            inside.append((place, ticks[end][1]))
        at = at + 1 if end is None else end + 1
    pieces, start = [], 0
    for bar in bars:
        if not any(first < bar < end for first, end in inside):
            pieces.append(line[start:bar])
            start = bar + 1
    pieces.append(line[start:])
    if len(pieces) > 1 and not pieces[-1].strip(" "):
        pieces.pop()
    return [piece.strip(" ") for piece in pieces]


def table_of(block: str) -> list[str] | None:
    """How the columns of a table are aligned, or None when the block is none: its second line rules it."""
    head, _, rest = block.partition("\n")
    head, rule = head.strip(" "), rest.partition("\n")[0].strip(" ")
    if "|" not in head or "-" not in rule or set(rule) - set("|:- "):
        return None
    columns = cells_of(rule)
    if len(cells_of(head)) != len(columns) or len(columns) == 1 and not all(re.search(r"^\||(?<!\\)\|$", line.strip(" ")) for line in block.split("\n")):
        return None
    return [{(True, True): "center", (True, False): "left", (False, True): "right", (False, False): ""}[column[:1] == ":", column[-1:] == ":"] for column in columns]


def unclosed(text: str, tag: str) -> int:
    """How many more times a tag of HTML is opened than closed."""
    return len(re.findall(rf"<{tag}\b(?![^<>]*/>)", text, re.IGNORECASE)) - len(re.findall(rf"</{tag}\s*>", text, re.IGNORECASE))


def from_markdown(text: str, layout: str | None = None) -> str:
    """Markdown in storage format as the connector's md2conf and Python-Markdown write it: a list, a table and a
    numbered item need an empty line before them, and what is nested is four spaces further in."""
    # The code of each block, its language and its lines as they were.
    kept: list[tuple[str, str, list[str]]] = []

    def fenced(lines: list[str]) -> list[str]:
        """The lines with each block of code as one, the block's number between two \\0."""
        found: list[str] = []
        opened: tuple[int, str, str, str] | None = None
        for line in lines:
            found.append(line)
            if not opened:
                prefix = re.match("[> ]*", line)[0]
                if fence := FENCE.fullmatch(line[len(prefix):]):
                    opened = len(found) - 1, prefix, fence[1], fence[2] or ""
                continue
            start, prefix, fence, language = opened
            before = re.match("[> ]*", line[:len(prefix)])[0]
            content, quotes, level = line[len(before):], before.count(">"), prefix.count(">")
            if quotes > level or (content.strip() and len(before) < len(prefix)) or (quotes < level and content.strip() and not found[-2].strip("> ")):
                opened = None
            elif re.fullmatch(re.escape(fence) + " *", content):
                code = "\n".join(inner[len(prefix):] for inner in found[start + 1:-1])
                kept.append((code.rstrip(), language, [inner[len(prefix):] for inner in found[start:]]))
                found[start:] = [f"{prefix}\0{len(kept) - 1}\0"]
                opened = None
        return found

    def written(text: str) -> str:
        return html.escape(re.sub(r"&(?:#[0-9]{1,7}|#x[0-9a-fA-F]{1,6}|\w+);", lambda found: html.unescape(found.group()), text), quote=False)

    def inline(text: str, depth: int = 0) -> str:
        if depth > 20:
            return written(text)
        pieces, place = [], 0
        while found := INLINE.search(text, place):
            pieces.append(written(text[place:found.start()]))
            place = found.end()
            part = found.groupdict()
            if part["escaped"]:
                pieces.append(html.escape(part["escaped"], quote=False))
            elif part["code"]:
                pieces.append(f"<code>{html.escape(part['code'].strip(), quote=False)}</code>")
            elif part["break"]:
                pieces.append("<br/>\n")
            elif part["source"]:
                pieces.append(f'<img src="{html.escape(part["source"])}" alt="{html.escape(part["alt"])}"/>')
            elif part["link"]:
                pieces.append(f'<a href="{html.escape(part["link"])}">{inline(part["words"], depth + 1)}</a>')
            elif part["auto"]:
                pieces.append(f'<a href="{html.escape(part["auto"])}">{html.escape(part["auto"], quote=False)}</a>')
            elif address := part["address"]:
                while address[-1] in "?!.,:;*_~^'\"" or address[-1] in ")]" and address.count(address[-1]) > address.count({")": "(", "]": "["}[address[-1]]):
                    address = address[:-1]
                place = found.start() + len(address)
                pieces.append(f'<a href="{"http://" if address[0] == "w" else ""}{html.escape(address)}">{html.escape(address, quote=False)}</a>')
            elif part["mail"]:
                pieces.append(f'<a href="mailto:{html.escape(part["mail"])}">{part["mail"]}</a>')
            elif part["tag"]:
                pieces.append(part["tag"].replace("<x-code", "&lt;x-code"))
            else:
                name = next(name for name in TAGS if part[name])
                pieces.append(f"<{TAGS[name]}>{inline(part[name], depth + 1)}</{TAGS[name]}>")
        return "".join(pieces) + written(text[place:])

    def add(parent: ElementTree.Element, tag: str, text: str | None = None) -> ElementTree.Element:
        node = ElementTree.SubElement(parent, tag)
        node.text = text
        return node

    def parse(parent: ElementTree.Element, blocks: list[str], state: str = "", depth: int = 0) -> None:
        """Adds what some blocks, the parts between empty lines, are. ``state`` is what they are in."""
        if depth > 100:
            raise Fault("Error parsing xhtml: it is nested more than 100 levels deep")
        blocks = blocks[::-1]
        while blocks:
            block = blocks.pop()
            last = parent[-1] if len(parent) else None
            if not block.strip("\n"):
                continue
            block = block.lstrip("\n")
            if tag := HTML_BLOCK.match(block):
                parts, left = [block], unclosed(block, tag[1])
                while left > 0 and blocks:
                    parts.append(blocks.pop())
                    left += unclosed(parts[-1], tag[1])
                add(parent, "x-html", "\n\n".join(parts))
            elif block.startswith("    ") and state != "detabbed" and (parent.tag == "li" or last is not None and last.tag in ITEMS):
                indented(parent, block, state, depth)
            elif block.startswith("    "):
                # Blocks of code in it are as they were.
                block = re.sub("(?m)^(.*)\0([0-9]+)\0", lambda found: "\n".join(found[1] + line for line in kept[int(found[2])][2]), block)
                lines = block.split("\n")
                end = next((number for number, line in enumerate(lines) if not line.startswith("    ") and line.strip()), len(lines))
                code = "\n".join(line[4:] for line in lines[:end]).rstrip()
                if last is not None and last.tag == "x-code" and last.get("indented"):
                    number = int(last.get("n"))
                    kept[number] = (f"{kept[number][0]}\n\n{code}", "", [])
                else:
                    kept.append((code, "", []))
                    add(parent, "x-code").attrib.update(n=str(len(kept) - 1), indented="1")
                if lines[end:]:
                    blocks.append("\n".join(lines[end:]))
            elif columns := table_of(block):
                table, lines = add(parent, "table"), block.split("\n")
                for part, tag, rows in (("thead", "th", lines[:1]), ("tbody", "td", lines[2:] or [""])):
                    body = add(table, part)
                    for line in rows:
                        cells, row = cells_of(line), add(body, "tr")
                        for number, column in enumerate(columns):
                            cell = add(row, tag, cells[number] if number < len(cells) else "")
                            if column:
                                cell.set("style", f"text-align: {column};")
            elif heading := re.search("^(#{1,6})(.*)$", block, re.MULTILINE):
                if before := block[:heading.start()].rstrip("\n"):
                    parse(parent, [before], state, depth + 1)
                title = heading[2].rstrip("#")
                add(parent, f"h{len(heading[1])}", (title + "#" if title.endswith("\\") and title != heading[2] else title).strip())
                if after := block[heading.end() + 1:]:
                    blocks.append(re.sub("(?m)^    ", "", after) if state == "loose" else after)
            elif heading := re.match(r"(.*)\n(=+|-+) *(?:\n|$)", block):
                add(parent, "h1" if heading[2][0] == "=" else "h2", heading[1].strip())
                if after := block[heading.end():]:
                    blocks.append(after)
            elif rule := RULE.search(block):
                if before := block[:rule.start()].rstrip("\n"):
                    parse(parent, [before], state, depth + 1)
                add(parent, "hr")
                if after := block[rule.end():].lstrip("\n"):
                    blocks.append(after)
            elif tag := next((tag for tag, item in ITEMS.items() if item.match(block)), None):
                listing(parent, tag, block, depth)
            elif mark := re.search("^ {0,3}>", block, re.MULTILINE):
                if before := block[:mark.start()].rstrip("\n"):
                    parse(parent, [before], state, depth + 1)
                    last = parent[-1] if len(parent) else None
                inner = "\n".join("" if line.strip() == ">" else re.sub("^ {0,3}> ?", "", line) for line in block[mark.start():].split("\n"))
                parse(last if last is not None and last.tag == "blockquote" else add(parent, "blockquote"), inner.split("\n\n"), "quote", depth + 1)
            elif block.strip():
                if state != "list":
                    add(parent, "p", block.lstrip())
                elif last is not None:
                    last.tail = f"{last.tail or ''}\n{block}"
                else:
                    parent.text = f"{parent.text}\n{block}" if parent.text else block.lstrip()

    def loosen(item: ElementTree.Element) -> None:
        """The text of an item that an empty line follows is a paragraph."""
        if item.text:
            paragraph = ElementTree.Element("p")
            paragraph.text, item.text = item.text, ""
            item.insert(0, paragraph)

    def listing(parent: ElementTree.Element, tag: str, block: str, depth: int) -> None:
        items: list[list[str]] = []
        for line in block.split("\n"):
            if item := ITEMS[tag].match(line):
                items.append([item[2]])
            elif NESTED.match(line) and not items[-1][0].startswith("    "):
                items.append([line])
            else:
                items[-1].append(line)
        last = parent[-1] if len(parent) else None
        if last is not None and last.tag == tag:
            within = last
            loosen(within[-1])
            if len(within[-1]) and (tail := within[-1][-1].tail):
                within[-1][-1].tail = ""
                add(within[-1], "p", tail.lstrip())
            parse(add(within, "li"), ["\n".join(items.pop(0))], "loose", depth + 1)
        else:
            within = parent if parent.tag in ITEMS else add(parent, tag)
        for item in items:
            parse(within[-1] if item[0].startswith("    ") else add(within, "li"), ["\n".join(item)], "list", depth + 1)

    def indented(parent: ElementTree.Element, block: str, state: str, depth: int) -> None:
        """What is under an item of a list, by how far in it is."""
        wanted, level, under = (len(block) - len(block.lstrip(" "))) // 4, int(state == "list"), parent
        while wanted > level and len(under) and under[-1].tag in ("ul", "ol", "li"):
            under = under[-1]
            level += under.tag != "li"
        block = re.sub(f"(?m)^{' ' * 4 * level}", "", block)
        if parent.tag == "li":
            parse(parent[-1] if len(parent) and parent[-1].tag in ITEMS else parent, [block], "detabbed", depth + 1)
        elif under.tag == "li":
            parse(under, [block], "detabbed", depth + 1)
        elif len(under) and under[-1].tag == "li":
            loosen(under[-1])
            parse(under[-1], block.split("\n\n"), "detabbed", depth + 1)
        else:
            parse(add(under, "li"), [block], "detabbed", depth + 1)

    def page(node: ElementTree.Element) -> str:
        """The HTML of what parse() made, without the tags of a paragraph that is one block of code."""
        if node.tag == "x-code":
            return f'<x-code n="{node.get("n")}"/>'
        if node.tag == "x-html":
            return re.sub("\0([0-9]+)\0", r'<x-code n="\1"/>', node.text.replace("<x-code", "&lt;x-code"))
        inner = re.sub("\0([0-9]+)\0", r'<x-code n="\1"/>', inline(node.text or "")) + "".join(page(child) + re.sub("\0([0-9]+)\0", r'<x-code n="\1"/>', inline(child.tail or "")) for child in node)
        if node.tag == "p" and re.fullmatch(r'\s*<x-code n="[0-9]+"/>\s*', inner):
            return inner
        style = f' style="{node.get("style")}"' if "style" in node.attrib else ""
        return f"<{node.tag}{style}>{inner}</{node.tag}>"

    def inner(node: ElementTree.Element, skip: int = 0) -> str:
        """What is in a node. Spaces alone between two tags are lost when nothing but tags is before them, but between
        bold and italic words."""
        words = "" if (node.text or "").isspace() and len(node) else (node.text or "")[skip:]
        spoken = bool(words)
        pieces = [html.escape(words.replace("\n", " "), quote=False)]
        for number, child in enumerate(node):
            tail, after = child.tail or "", node[number + 1].tag if number + 1 < len(node) else ""
            if tail.isspace() and not spoken and not ({child.tag, after} <= {"strong", "em"} and "\n" not in tail):
                tail = ""
            spoken |= bool(tail.strip())
            pieces += [stored(child), html.escape(tail.replace("\n", " "), quote=False)]
        return "".join(pieces)

    def shown(cell: ElementTree.Element) -> bool:
        return bool("".join(cell.itertext()).strip()) or any(part.tag in ("img", "x-code") for part in cell.iter())

    def grouped(node: ElementTree.Element) -> None:
        """Puts the words of an item or a cell in paragraphs."""
        children, paragraph = list(node), ElementTree.Element("p")
        paragraph.text, found = node.text, [paragraph]
        for child in children:
            node.remove(child)
            if child.tag in APART:
                paragraph = ElementTree.Element("p")
                paragraph.text, child.tail = child.tail, None
                found += [child, paragraph]
            else:
                paragraph.append(child)
        node.text = None
        for part in found:
            if part.tag == "p":
                part.text = (part.text or "").lstrip()
                if len(part):
                    part[-1].tail = (part[-1].tail or "").rstrip()
                else:
                    part.text = part.text.rstrip()
            if part.tag != "p" or part.text or len(part):
                node.append(part)

    def stored(node: ElementTree.Element, top: bool = False) -> str:
        """A node of the page in storage format."""
        tag, attributes = re.sub(r"^\{(\w+)\}", r"\1:", node.tag), {re.sub(r"^\{(\w+)\}", r"\1:", key): value for key, value in node.items()}
        if tag == "x-code":
            code, language, _ = kept[int(node.get("n"))]
            language = LANGUAGES.get(language, language)
            code = code.replace("]]>", "]]]]><![CDATA[>")
            return (
                f'<ac:structured-macro ac:name="code" ac:schema-version="1"><ac:parameter ac:name="language">{language if language in KNOWN_LANGUAGES else "none"}</ac:parameter>'
                f"<ac:plain-text-body><![CDATA[{code}]]></ac:plain-text-body></ac:structured-macro>"
            )
        if tag == "p" and len(node) == 1 and not node.text and not node[0].tail:
            if node[0].tag == "img":
                return stored(node[0])
            if top and node[0].tag == "a" and re.match(r"\w[\w+.-]*:|//", address := node[0].get("href", "")):
                return f'<a href="{html.escape(address)}" data-card-appearance="block">{html.escape(node[0].text or address, quote=False)}</a>'
        if tag == "img":
            source = html.escape(attributes.get("src", ""))
            inside = f'<ri:url ri:value="{source}"/>' if re.match(r"\w+:|/", source) else f'<ri:attachment ri:filename="{source}"/>'
            return f'<ac:image ac:alt="{html.escape(attributes.get("alt", ""))}">{inside}</ac:image>'
        if tag == "ul" and len(node) and all(re.match(r"\[[ xX]\]", child.text or "") for child in node):
            tasks = "".join(
                f"<ac:task><ac:task-status>{'incomplete' if child.text[1] == ' ' else 'complete'}</ac:task-status><ac:task-body>{inner(child, skip=3).strip()}</ac:task-body></ac:task>" for child in node
            )
            return f"<ac:task-list>{tasks}</ac:task-list>"
        text = ""
        if tag == "a":
            attributes.pop("title", None)
            if not re.match(r"\w[\w+.-]*:|//|#|$", attributes.get("href", "")):
                # A link into the author's own files, which the connector does not have.
                del attributes["href"]
                text = "❌ "
        elif tag == "ol":
            attributes["start"] = "1"
        elif tag == "ins":
            tag = "u"
        elif tag == "mark":
            tag, attributes = "span", {"style": "background-color: rgb(254,222,200);"}
        elif tag in ("li", "td", "th"):
            grouped(node)
        elif tag == "table":
            for head in node.findall("thead"):
                if not any(shown(cell) for row in head for cell in row):
                    node.remove(head)
            rows = list(node.iter("tr"))
            if rows and all(len(row) > 1 and not shown(row[1]) for row in rows):
                # md2conf takes an empty second column for the sign that the first is a heading.
                for row in rows:
                    row[0].tag = "th"
                    row.remove(row[1])
            attributes = {"data-table-width": TABLE_WIDTHS[layout], "data-layout": layout} if layout else {"data-layout": "default"}
        text += inner(node)
        opening = tag + "".join(f' {key}="{html.escape(value)}"' for key, value in attributes.items())
        return f"<{opening}>{text}</{tag}>" if text else f"<{opening}/>"

    lines = [line if line.strip(" ") else "" for line in fenced(text.replace("\r\n", "\n").replace("\r", "\n").expandtabs(4).split("\n"))]
    root = ElementTree.Element("div")
    parse(root, "\n".join(lines).rstrip("\n").split("\n\n"))
    tree = storage("".join(map(page, root)))
    body = "".join(stored(node, top=True) + html.escape((node.tail or "").strip()) for node in tree)
    storage(body)  # A prefix that HTML in the text declares is lost.
    return body


# JQL and CQL.
TOKEN = re.compile(r"""\s*(?:(?P<word>cf\[[0-9]{1,18}\])|(?P<text>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(?P<sign><=|>=|!=|!~|&&|\|\||[=<>~!(),])|(?P<bare>[^\s"'=<>~!(),&|]+))""", re.DOTALL)
MOMENT = re.compile(r"([0-9]{4})[-/]([0-9]{1,2})[-/]([0-9]{1,2})(?: ([0-9]{1,2}):([0-9]{2}))?")
COMPARE = {">": gt, ">=": ge, "<": lt, "<=": le}
OPPOSITE = {"=": "!=", "in": "not in", "is": "is not", "~": "!~", ">": "<=", "<": ">="}
OPPOSITE |= {value: key for key, value in OPPOSITE.items()}
PERIOD = {"day": "d", "week": "w", "month": "M", "year": "y"}


class Query:
    """A query in ``language``, its clauses joined and tested as that language does (Jql, Cql)."""

    language: str

    def __init__(self, app: "Atlassian", text: str) -> None:
        self.app, self.place = app, 0
        self.tokens: list[tuple[str, str, int]] = []
        at = 0
        while text[at:].strip():
            found = TOKEN.match(text, at)
            if not found:
                raise Fault(f"Error in the {self.language} Query: it cannot be read from character {at + 1} on: {text[at:at + 20].strip()}")
            kind, value = next((kind, value) for kind, value in found.groupdict().items() if value is not None)
            if kind == "text":
                value = re.sub(r"\\(?:u([0-9a-fA-F]{4})|(.))", lambda escape: chr(int(escape[1], 16)) if escape[1] else escape[2], value[1:-1], flags=re.DOTALL)
                if re.search("[\ud800-\udfff]", value):
                    raise Fault(f"Error in the {self.language} Query: an escape stands for no character")
            elif kind == "bare" and (odd := re.search(r"[*/%+$#@?;^\[\]{}]", value)):
                raise Fault(f"Error in the {self.language} Query: The character '{odd.group()}' is a reserved {self.language} character. You must enclose it in a string. (line 1, character {at + 1})")
            self.tokens.append(("word" if kind == "bare" else kind, value, at + 1))
            at = found.end()

    def next(self) -> tuple[str, str]:
        return self.tokens[self.place][:2] if self.place < len(self.tokens) else ("end", "")

    def given(self, *values: str) -> str | None:
        """The next token, passed over, when it is one of ``values``: signs, or words in lower case."""
        kind, value = self.next()
        if kind in ("word", "sign") and value.lower() in values:
            self.place += 1
            return value.lower()
        return None

    def wrong(self, expected: str) -> Fault:
        kind, value = self.next()
        return Fault(f"Error in the {self.language} Query: Expecting {expected} but got {'the end of the query' if kind == 'end' else repr(value)}.")

    def value(self) -> str:
        kind, value = self.next()
        if kind not in ("word", "text"):
            raise self.wrong("a value")
        self.place += 1
        return value

    def operand(self) -> tuple[str, str, list[str]]:
        """A value: its kind (text, call or empty), its text or the function's name, and the function's arguments."""
        kind, value = self.next()[0], self.value()
        if kind == "word" and value.lower() in ("empty", "null"):
            return "empty", value, []
        if kind == "word" and self.given("("):
            arguments: list[str] = []
            while not self.given(")"):
                if arguments and not self.given(","):
                    raise self.wrong("',' or ')'")
                arguments.append(self.value())
            return "call", value.lower(), arguments
        return "text", value, []

    def clause(self, negative: bool = False) -> Callable[[Any], bool]:
        field = self.value()
        operator = self.given("=", "!=", "~", "!~", ">", ">=", "<", "<=", "in", "is", "not", "was", "changed")
        if operator in ("was", "changed"):
            raise unsupported(f"{self.language}'s {operator.upper()}, a search of an issue's history,")
        if operator == "not":
            if not self.given("in"):
                raise self.wrong("'IN'")
            operator = "not in"
        elif operator == "is" and self.given("not"):
            operator = "is not"
        elif not operator:
            raise self.wrong("either '=', '!=', '<', '>', '<=', '>=', '~', '!~', 'IN' or 'IS'")
        if operator in ("in", "not in") and self.given("("):
            operands = [self.operand()]
            while not self.given(")"):
                if not self.given(","):
                    raise self.wrong("',' or ')'")
                operands.append(self.operand())
        else:
            operands = [self.operand()]
            if operator in ("in", "not in") and operands[0][0] != "call":
                raise self.wrong("a list in parentheses")
        if self.language == "JQL" and operator == "!~" and field.lower() in ("text", "textfields"):
            raise self.unsupported_operator(operator, field)
        return self.test(field, OPPOSITE[operator] if negative else operator, operands)

    def test(self, field: str, operator: str, operands: list[tuple[str, str, list[str]]]) -> Callable[[Any], bool]:
        raise NotImplementedError

    def order(self) -> list[tuple[str, str | None]]:
        """The ORDER BY at the end of the query: fields and directions."""
        found = []
        if self.given("order"):
            if not self.given("by"):
                raise self.wrong("'BY'")
            found.append((self.value(), self.given("asc", "desc")))
            while self.given(","):
                found.append((self.value(), self.given("asc", "desc")))
        if self.next()[0] != "end":
            raise self.wrong("'OR', 'AND' or the end of the query")
        return found

    def unsupported_operator(self, operator: str, field: str) -> Fault:
        return Fault(f"The operator '{operator}' is not supported by the '{field}' field.")

    def moment(self, operand: tuple[str, str, list[str]], field: str) -> tuple[datetime, bool]:
        """The time a value stands for, in the site's time zone, and whether it is a day named without a time."""
        kind, value, arguments = operand
        now, zone = self.app.now, self.app.zone
        try:
            if kind == "call":
                if value == "now" and (not arguments or self.language == "CQL" and len(arguments) == 1):
                    step = re.fullmatch(r"([+-]?[0-9]{1,6})([yMwdhm])", arguments[0]) if arguments else None
                    if arguments and not step:
                        raise Fault(f"The duration '{arguments[0]}' given to now() is not valid: use (+/-)nn(y|M|w|d|h|m).")
                    return self.shifted(now, int(step[1]), step[2]) if step else now, False
                found = re.fullmatch("(start|end)of(day|week|month|year)", value)
                if not found or len(arguments) > 1:
                    raise unsupported(f"The function {value}({', '.join(arguments)}) for the field '{field}'")
                natural = PERIOD[found[2]]
                if arguments:
                    step = re.fullmatch(r"([+-]?[0-9]{1,6})([yMwdhm]?)", arguments[0].strip())
                    if not step:
                        raise Fault(f"The duration '{arguments[0]}' given to {value}() is not valid: use (+/-)nn(y|M|w|d|h|m).")
                    now = self.shifted(now, int(step[1]), step[2] or natural)
                day = now.replace(hour=0, minute=0, second=0, microsecond=0)
                start = {"d": day, "w": day - timedelta(days=(day.weekday() + 1) % 7), "M": day.replace(day=1), "y": day.replace(month=1, day=1)}[natural]
                if found[1] == "start":
                    return start.replace(fold=0), False
                return self.shifted(self.shifted(start, 1, natural).replace(fold=0), -1, "s"), False
            text = value.strip()
            if found := MOMENT.fullmatch(text):
                parts = [int(part) for part in found.groups() if part]
                return datetime(*parts, tzinfo=zone), not found[4]
            if re.fullmatch("[0-9]{6,15}", text):
                return datetime.fromtimestamp(int(text) / 1000, zone), False
            if re.fullmatch(r"[+-]?\s*(?:[0-9]{1,6}|(?:[0-9]{1,6}[wdhm]\s*)+)", text):
                sign = -1 if text[0] == "-" else 1
                for number, unit in re.findall(r"([0-9]+)([wdhm]?)", text):
                    now = self.shifted(now, sign * int(number), unit or "m")
                return now, False
        except (ValueError, OverflowError) as error:
            raise Fault(f"Date value '{value}' for field '{field}' is invalid: {error}.") from error
        raise Fault(f"Date value '{value}' for field '{field}' is invalid. Valid formats include: 'yyyy/MM/dd HH:mm', 'yyyy-MM-dd HH:mm', 'yyyy/MM/dd', 'yyyy-MM-dd', or a period format e.g. '-5d', '4w 2d'.")

    def shifted(self, moment: datetime, number: int, unit: str) -> datetime:
        """``moment`` moved: hours and minutes by the clock's running, days and more by the calendar."""
        if unit in "yM":
            month = moment.year * 12 + moment.month - 1 + number * (12 if unit == "y" else 1)
            if not 12 <= month < 119988:
                raise Fault("A date of the query is out of range.")
            first = moment.replace(year=month // 12, month=month % 12 + 1, day=1)
            last = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            return first.replace(day=min(moment.day, last.day))
        if unit in "wd":
            return moment + timedelta(days=number * (7 if unit == "w" else 1))
        return (moment.astimezone(UTC) + timedelta(seconds=number * {"h": 3600, "m": 60, "s": 1}[unit])).astimezone(self.app.zone)

    def compare(self, operator: str, field: str, get: Callable[[Any], Any], values: list[Any]) -> Callable[[Any], bool]:
        """A test of something with an order. An empty one matches nothing but IS EMPTY."""
        if operator in ("in", "="):
            return lambda item: get(item) is not None and get(item) in values
        if operator in ("not in", "!="):
            return lambda item: get(item) is not None and get(item) not in values
        if operator not in COMPARE:
            raise self.unsupported_operator(operator, field)
        return lambda item: get(item) is not None and COMPARE[operator](get(item), values[0])


def ordered(items: list[Any], keys: list[tuple[Callable[[Any], Any], bool]]) -> list[Any]:
    """``items`` by ``keys``, each with whether it goes down; the empty ones last."""
    for key, down in reversed(keys):
        filled = [item for item in items if key(item) is not None]
        items = sorted(filled, key=key, reverse=down) + [item for item in items if key(item) is None]
    return items


JQL_FIELDS = {
    "assignee": "assignee", "reporter": "reporter", "creator": "creator",
    "created": "created", "createddate": "created", "updated": "updated", "updateddate": "updated", "resolved": "resolved", "resolutiondate": "resolved",
    "due": "due", "duedate": "due", "labels": "labels", "component": "component", "fixversion": "fixVersion", "affectedversion": "affectedVersion",
    "parent": "parent", "epic link": "parent", "parentepic": "parentEpic", "project": "project", "space": "project", "priority": "priority", "resolution": "resolution", "status": "status",
    "statuscategory": "statusCategory", "type": "type", "issuetype": "type", "worktype": "type", "sprint": "sprint",
    "key": "key", "issuekey": "key", "id": "key", "issue": "key", "workitem": "key", "workitemkey": "key",
    "summary": "summary", "description": "description", "comment": "comment", "text": "text", "textfields": "text",
    "originalestimate": "originalEstimate", "timeoriginalestimate": "originalEstimate", "remainingestimate": "remainingEstimate", "timeestimate": "remainingEstimate", "timespent": "timeSpent",
    "worklogauthor": "worklogAuthor", "worklogdate": "worklogDate", "rank": "rank",
}
# The kinds of its own fields that Jira names in brackets, and the data's types they are.
EDITOR_KINDS = {
    "dropdown": ("option",), "checkboxes": ("options",), "radio buttons": ("option",), "select list (single choice)": ("option",), "select list (multiple choices)": ("options",),
    "short text": ("text",), "paragraph": ("paragraph",), "number": ("number",), "date": ("date",), "people": ("user",), "user picker (single user)": ("user",), "labels": ("labels",),
}
JQL_LATER = {"filter", "savedfilter", "request", "searchrequest", "votes", "voter", "watchers", "watcher", "lastviewed", "attachments", "environment", "level", "category", "worklogcomment",
             "issuelink", "issuelinktype", "hierarchylevel", "approvals", "development", "issue.property", "workratio"}


class Jql(Query):
    language = "JQL"

    def __init__(self, app: "Atlassian", text: str) -> None:
        super().__init__(app, text)
        self.matches = None if self.next()[1].lower() == "order" or self.next()[0] == "end" else self.either(0)
        self.keys = [self.sorting(field, direction) for field, direction in self.order()]

    def either(self, depth: int, negative: bool = False) -> Callable[[Record], bool]:
        tests = [self.every(depth, negative)]
        while self.given("or", "||"):
            tests.append(self.every(depth, negative))
        return lambda issue: (all if negative else any)(test(issue) for test in tests)

    def every(self, depth: int, negative: bool) -> Callable[[Record], bool]:
        tests = [self.one(depth, negative)]
        while self.given("and", "&&"):
            tests.append(self.one(depth, negative))
        return lambda issue: (any if negative else all)(test(issue) for test in tests)

    def one(self, depth: int, negative: bool) -> Callable[[Record], bool]:
        """NOT turns each clause under it into its opposite, so that it too never matches an empty field."""
        if depth > 50:
            raise Fault("Error in the JQL Query: it is nested too deeply.")
        if self.given("not", "!"):
            return self.one(depth + 1, not negative)
        if self.given("("):
            test = self.either(depth + 1, negative)
            if not self.given(")"):
                raise self.wrong("')'")
            return test
        return self.clause(negative)

    def field(self, name: str) -> tuple[str, Record | None]:
        """The field ``name`` is, and its definition when it is the site's own."""
        if known := JQL_FIELDS.get(name.lower()):
            return known, None
        if name in ("cf[10020]", SPRINT):
            return "sprint", None
        number = re.fullmatch(r"cf\[([0-9]+)\]", name)
        # Jira's editor writes a field that shares its name with its kind behind it: "Severity[Dropdown]".
        kinds = re.fullmatch(r"(.+)\[([A-Za-z ()]+)\]", name)
        if kinds and kinds[2].lower() in EDITOR_KINDS:
            name = kinds[1]
        for own in self.app.state.get("fields", []):
            if own["id"] == (f"customfield_{number[1]}" if number else name) or own["name"].lower() == name.lower() and (not kinds or own["type"] in EDITOR_KINDS.get(kinds[2].lower(), ())):
                return own["name"], own
        if name.lower() in JQL_LATER:
            raise unsupported(f"JQL's field '{name}'")
        raise Fault(f"Field '{name}' does not exist or you do not have permission to view it.")

    def sorting(self, name: str, direction: str | None) -> tuple[Callable[[Record], Any], bool]:
        app, (field, own) = self.app, self.field(name)
        down = field in ("created", "updated", "resolved", "priority") if direction is None else direction == "desc"
        ranks = {issue["key"]: number for number, issue in enumerate(app.state.get("issues", []))}
        keys: dict[str, Callable[[Record], Any]] = {
            "key": lambda issue: number_of(issue["key"]), "rank": lambda issue: ranks[issue["key"]], "summary": lambda issue: fold(issue["summary"]),
            "project": lambda issue: fold(app.project_of(issue)["name"]), "priority": lambda issue: -app.position("priorities", issue["priority"]),
            "status": lambda issue: app.position("statuses", issue["status"]), "type": lambda issue: app.position("issue_types", issue["type"]),
            "statusCategory": lambda issue: list(CATEGORIES).index(app.named["statuses"][issue["status"]]["category"]),
            "resolution": lambda issue: app.position("resolutions", issue["resolution"]) if "resolution" in issue else None,
            "assignee": lambda issue: fold(app.users[issue["assignee"]]["name"]) if "assignee" in issue else None,
            "reporter": lambda issue: fold(app.users[issue["reporter"]]["name"]), "creator": lambda issue: fold(app.users[app.creator(issue)]["name"]),
            "due": lambda issue: issue.get("due"), "parent": lambda issue: number_of(issue["parent"]) if "parent" in issue else None,
            "sprint": lambda issue: max(map(int, app.sprints_of(issue)), default=None),
            "originalEstimate": lambda issue: issue.get("original_estimate"), "remainingEstimate": remaining, "timeSpent": time_spent,
            "fixVersion": lambda issue: min(app.version_orders(issue, "fix_versions"), default=None), "affectedVersion": lambda issue: min(app.version_orders(issue, "versions"), default=None),
        }
        if field in ("created", "updated", "resolved"):
            return lambda issue: when(issue[field]) if field in issue else None, down
        if own and own["type"] in ("number", "date", "text", "option"):
            return lambda issue: fold(value) if isinstance(value := issue.get("custom", {}).get(own["id"]), str) else value, down
        if field not in keys or own:
            raise Fault(f"Not able to sort using field '{name}'.")
        return keys[field], down

    def test(self, field: str, operator: str, operands: list[tuple[str, str, list[str]]]) -> Callable[[Record], bool]:
        app, name, (field, own) = self.app, field, self.field(field)
        kind = own["type"] if own else {"created": "moment", "updated": "moment", "resolved": "moment", "due": "date", "worklogDate": "date", "summary": "text", "description": "text", "comment": "text", "text": "text",
                                        "originalEstimate": "seconds", "remainingEstimate": "seconds", "timeSpent": "seconds"}.get(field, "choice")
        if field == "rank":
            raise unsupported(f"A search by JQL's field '{name}'")

        def held(issue: Record) -> list[Any]:
            """What the issue holds in the field."""
            if own:
                value = issue.get("custom", {}).get(own["id"])
                return value if isinstance(value, list) else [] if value is None else [value]
            if field == "comment":
                return [comment["body"] for comment in issue.get("comments", [])]
            if field == "text":
                custom = [value for own in app.state.get("fields", []) if own["type"] in ("text", "paragraph") and (value := issue.get("custom", {}).get(own["id"]))]
                return [issue["summary"], *([issue["description"]] if "description" in issue else []), *(comment["body"] for comment in issue.get("comments", [])), *custom]
            if kind == "moment":
                return [when(issue[field]).replace(second=0)] if field in issue else []
            if kind == "seconds":
                value = {"originalEstimate": lambda issue: issue.get("original_estimate"), "remainingEstimate": remaining, "timeSpent": time_spent}[field](issue)
                return [] if value is None else [value]
            if field in ("fixVersion", "affectedVersion"):
                return app.version_ids(issue, "fix_versions" if field == "fixVersion" else "versions")
            if field == "worklogDate":
                return [when(worklog["started"]).astimezone(app.zone).date().isoformat() for worklog in issue.get("worklogs", [])]
            if field == "parentEpic":
                # What is in an epic, and the subtasks of that.
                above = [issue["key"]]
                while parent := app.issues[above[-1]].get("parent"):
                    above.append(parent)
                return [key for key in above[1:] if app.level(app.issues[key]) == 1]
            if field == "worklogAuthor":
                return [worklog["author"] for worklog in issue.get("worklogs", [])]
            if field == "sprint":
                return app.sprints_of(issue)
            if field in ("labels", "component"):
                return [fold(value) for value in issue.get({"component": "components"}.get(field, field), [])]
            value = {"key": issue["key"], "project": issue["key"].rpartition("-")[0], "creator": app.creator(issue), "statusCategory": app.named["statuses"][issue["status"]]["category"]}.get(field, issue.get(field))
            return [] if value is None else [value]

        def equal(value: str) -> str:
            """A value of the site's own fields as comparisons take it."""
            return fold(value) if kind in ("option", "options", "labels") else value

        if any(operand[0] == "empty" for operand in operands):
            if operator not in ("is", "is not", "=", "!=") or field in ("key", "project", "type", "status", "creator", "parentEpic"):
                raise Fault(f"The value 'EMPTY' is not supported by the operator '{operator}' for the field '{name}'.")
            return lambda issue: bool(held(issue)) == (operator in ("is not", "!="))
        if operator in ("is", "is not"):
            raise Fault(f"The operator '{operator}' takes only EMPTY or NULL, not '{operands[0][1]}'.")
        if kind in ("text", "paragraph"):
            if operator not in ("~", "!~"):
                raise self.unsupported_operator(operator, name)
            if operands[0][0] != "text":
                raise unsupported(f"The function {operands[0][1]}() for the field '{name}'")
            match = text_query(operands[0][1], name)
            if operator == "~":
                return lambda issue: any(match(text) for text in held(issue))
            return lambda issue: bool(held(issue)) and not any(match(text) for text in held(issue))
        if operator in ("~", "!~"):
            raise self.unsupported_operator(operator, name)
        if kind in ("moment", "date"):
            values = [self.moment(operand, name)[0] for operand in operands]
            values = [value.date().isoformat() for value in values] if kind == "date" else [value.astimezone(UTC) for value in values]
            if field == "worklogDate":
                test = self.compare(operator, name, lambda value: value, values)
                return lambda issue: any(map(test, held(issue)))
            return self.compare(operator, name, lambda issue: next(iter(held(issue)), None), values)
        if kind in ("number", "seconds"):
            if any(operand[0] == "call" for operand in operands):
                raise unsupported(f"The function {operands[0][1]}() for the field '{name}'")
            if kind == "number" and (wrong := next((value for _, value, _ in operands if not re.fullmatch(r"[+-]?[0-9]{1,18}(\.[0-9]{1,18})?", value)), None)):
                raise Fault(f"Value '{wrong}' is invalid for the '{name}' custom field. Number expected.")
            values = [float(value) if kind == "number" else duration(value, name) for _, value, _ in operands]
            return self.compare(operator, name, lambda issue: next(iter(held(issue)), None), values)
        accepted = [value for operand in operands for value in self.values(field, own, operand, name, operator)]
        if operator in (">", ">=", "<", "<="):
            # What a value is compared by: a version and a key only with those of its project.
            places: dict[str, Callable[[Any], tuple[Any, Any]]] = {
                "priority": lambda value: ("", -app.position("priorities", value)), "fixVersion": lambda value: app.versions[value][:2],
                "affectedVersion": lambda value: app.versions[value][:2], "key": number_of,
            }
            if field not in places or own:
                raise self.unsupported_operator(operator, name)
            bounds = dict(map(places[field], accepted))
            return lambda issue: any(group in bounds and COMPARE[operator](place, bounds[group]) for group, place in map(places[field], held(issue)))
        if None in accepted:
            # Unresolved, which is no resolution.
            accepted = [value for value in accepted if value is not None]
            if operator in ("=", "in"):
                return lambda issue: not held(issue) or held(issue)[0] in accepted
            return lambda issue: bool(held(issue)) and held(issue)[0] not in accepted
        if operator in ("=", "in"):
            return lambda issue: any(equal(value) in accepted for value in held(issue))
        return lambda issue: bool(held(issue)) and not any(equal(value) in accepted for value in held(issue))

    def values(self, field: str, own: Record | None, operand: tuple[str, str, list[str]], name: str, operator: str) -> list[Any]:
        """What an issue may hold to match a value of a field that has a set of them: a Fault when there is none."""
        app, (kind, value, arguments) = self.app, operand
        missing = Fault(f"The value '{value}' does not exist for the field '{name}'.")
        if kind == "call":
            if value == "currentuser" and not arguments and (field in ("assignee", "reporter", "creator", "worklogAuthor") or own and own["type"] == "user"):
                return [app.state["me"]]
            if operator not in ("in", "not in"):
                if value not in ("latestreleasedversion", "earliestunreleasedversion"):
                    raise Fault(f"Operator '{operator}' does not support the list value '{value}()' for field '{name}'. Use IN.")
            elif field == "sprint" and value in ("opensprints", "closedsprints", "futuresprints") and not arguments:
                state = {"opensprints": "active", "closedsprints": "closed", "futuresprints": "future"}[value]
                return [sprint["id"] for sprint in app.sprints.values() if sprint["state"] == state]
            elif field == "type" and value in ("standardissuetypes", "subtaskissuetypes", "standardworktypes", "subtaskworktypes") and not arguments:
                return [kind["name"] for kind in app.state.get("issue_types", []) if (kind["level"] < 0) == value.startswith("subtask")]
            elif field == "key" and value in ("linkedissues", "linkedissue", "linkedworkitems") and arguments:
                return self.linked(arguments)
            if field in ("fixVersion", "affectedVersion"):
                found = {"releasedversions": True, "unreleasedversions": False, "latestreleasedversion": True, "earliestunreleasedversion": False}.get(value)
                if found is not None:
                    projects = [app.project_named(argument, name)["key"] for argument in arguments] or [project["key"] for project in app.state.get("projects", [])]
                    if value in ("releasedversions", "unreleasedversions"):
                        return [version for version, (project, _, record) in app.versions.items() if project in projects and record["released"] is found and not record.get("archived")]
                    if len(arguments) != 1:
                        raise Fault(f"The function {value}() takes one project.")
                    chosen = [version for version, (project, _, record) in app.versions.items() if project in projects and record["released"] is found and not record.get("archived")]
                    return chosen[-1:] if found else chosen[:1]
            raise unsupported(f"The function {value}() for the field '{name}'")
        if own:
            if own["type"] == "user":
                return [app.known_user(value) or self.stop(missing)]
            if own["type"] != "labels" and fold(value) not in map(fold, own.get("options", [])):
                raise Fault(f"The option '{value}' for field '{name}' does not exist.")
            return [fold(value)]
        if field in ("assignee", "reporter", "creator", "worklogAuthor"):
            return [app.known_user(value) or self.stop(missing)]
        if field == "labels":
            return [fold(value)]
        if field in ("key", "parent", "parentEpic"):
            found = next((issue["key"] for issue in app.state.get("issues", []) if issue["key"] == value.upper() or issue["id"] == value), None)
            return [found or self.stop(Fault(f"An issue with key '{value}' does not exist for field '{name}'."))]
        if field == "project":
            return [app.project_named(value, name)["key"]]
        if field == "resolution" and value.lower() == "unresolved":
            return [None]
        if field == "statusCategory":
            return [next((category for category, (number, key, _) in CATEGORIES.items() if value.lower() in (category.lower(), key, number)), None) or self.stop(missing)]
        if field == "sprint":
            return [sprint["id"] for sprint in app.sprints.values() if value == sprint["id"] or fold(value) == fold(sprint["name"])] or self.stop(missing)
        if field in ("fixVersion", "affectedVersion"):
            return [version for version, (_, _, record) in app.versions.items() if value == version or fold(value) == fold(record["name"])] or self.stop(missing)
        if field == "component":
            return [fold(part["name"]) for project in app.state.get("projects", []) for part in project.get("components", []) if value == part["id"] or fold(value) == fold(part["name"])] or self.stop(missing)
        kinds = {"priority": "priorities", "resolution": "resolutions", "status": "statuses", "type": "issue_types"}[field]
        return [part["name"] for part in app.state.get(kinds, []) if value == part["id"] or fold(value) == fold(part["name"])] or self.stop(missing)

    def stop(self, fault: Fault) -> Any:
        raise fault

    def linked(self, arguments: list[str]) -> list[str]:
        app, [key], kinds = self.app, self.values("key", None, ("text", arguments[0], []), "issue", "in"), arguments[1:]
        names = {word for kind in app.state.get("link_types", []) for word in (kind["inward"], kind["outward"], kind["name"])}
        if unknown := next((kind for kind in kinds if kind not in names), None):
            raise Fault(f"Issue link type '{unknown}' could not be found in function 'linkedIssues'.")
        found = []
        for link in app.state.get("links", []):
            kind = app.named["link_types"][link["type"]]
            if link["inward"] == key and (not kinds or {kind["outward"], kind["name"]} & set(kinds)):
                found.append(link["outward"])
            if link["outward"] == key and (not kinds or {kind["inward"], kind["name"]} & set(kinds)):
                found.append(link["inward"])
        return found


CQL_LATER = {"container", "favourite", "favorite", "macro", "mention", "watcher", "space.category", "space.type", "content.property"}


class Cql(Query):
    """A query of contents: pages, comments and spaces, or people, as records of what the fields hold."""

    language = "CQL"

    def __init__(self, app: "Atlassian", text: str) -> None:
        super().__init__(app, text)
        # The texts looked for in a title or a body, for ordering by relevance, and the types named.
        self.texts: list[Test] = []
        self.types: set[str] = set()
        self.matches = self.joined(0)
        self.keys = [self.sorting(field, direction) for field, direction in self.order()]

    def joined(self, depth: int) -> Callable[[Record], bool]:
        if depth > 50:
            raise Fault("Error in the CQL Query: it is nested too deeply.")
        if self.given("not", "!"):
            raise Fault("Error in the CQL Query: a negative expression cannot be the first clause.")
        tests = [("and", False, self.one(depth, first=True))]
        while joint := self.given("and", "or"):
            tests.append((joint, bool(self.given("not", "!")), self.one(depth)))

        def test(item: Record) -> bool:
            found = True
            for joint, negative, part in tests:
                held = part(item) != negative
                found = (found and held) if joint == "and" else (found or held)
            return found

        return test

    def one(self, depth: int, first: bool = False) -> Callable[[Record], bool]:
        if self.given("("):
            test = self.joined(depth + 1)
            if not self.given(")"):
                raise self.wrong("')'")
            return test
        start = self.place
        test = self.clause()
        if first and any(token[0] in ("sign", "word") and token[1].lower() in ("!=", "!~", "not") for token in self.tokens[start:start + 2]):
            raise Fault("Error in the CQL Query: a negative expression cannot be the first clause.")
        return test

    def sorting(self, field: str, direction: str | None) -> tuple[Callable[[Record], Any], bool]:
        name = field.lower()
        if name not in ("created", "lastmodified", "title", "id", "space", "type", "creator"):
            raise Fault(f"The field '{field}' cannot be used to order results.")
        return lambda item: item.get(name), direction == "desc"

    def test(self, field: str, operator: str, operands: list[tuple[str, str, list[str]]]) -> Callable[[Record], bool]:
        name = {"content": "id", "space.key": "space", "sitesearch": "text", "user.accountid": "user"}.get(field.lower(), field.lower())
        if name in CQL_LATER:
            raise unsupported(f"CQL's field '{field}'")
        if name not in ("ancestor", "contributor", "creator", "created", "id", "label", "lastmodified", "parent", "space", "space.title", "text", "title", "type", "user", "user.fullname", "creator.fullname", "contributor.fullname"):
            raise Fault(f"Could not parse cql : there is no field '{field}'")
        if any(operand[0] == "empty" for operand in operands) or operator in ("is", "is not"):
            raise Fault(f"Could not parse cql : CQL has no '{operator} EMPTY'")
        if name in ("created", "lastmodified"):
            if operator in ("in", "not in"):
                raise self.unsupported_operator(operator, field)
            moment, day = self.moment(operands[0], field)
            if day and operator in ("=", "!="):
                return lambda item: name in item and (item[name].astimezone(self.app.zone).date() == moment.date()) == (operator == "=")
            return self.compare(operator, field, lambda item: item[name].replace(second=0) if name in item else None, [moment.astimezone(UTC)])
        if name in ("text", "title", "space.title", "user.fullname", "creator.fullname", "contributor.fullname") and operator in ("~", "!~"):
            if operands[0][0] != "text":
                raise unsupported(f"The function {operands[0][1]}() for the field '{field}'")
            match = text_query(operands[0][1], field)
            self.texts.append(match)
            return lambda item: any(match(text) for text in item.get(name, ())) == (operator == "~")
        if operator not in ("=", "!=", "in", "not in") or name in ("text", "user.fullname", "creator.fullname", "contributor.fullname"):
            raise self.unsupported_operator(operator, field)
        accepted = set()
        for kind, value, arguments in operands:
            if kind == "call":
                if value != "currentuser" or arguments or name not in ("creator", "contributor", "user"):
                    raise unsupported(f"The function {value}({', '.join(arguments)}) for the field '{field}'")
                value = self.app.state["me"]
            elif name in ("creator", "contributor", "user") and value not in self.app.users:
                raise Fault(f"Could not parse cql : there is no user with the account id '{value}'")
            elif name == "type" and value.lower() not in ("page", "blogpost", "comment", "attachment", "whiteboard", "database", "embed", "folder", "space", "user"):
                raise Fault(f"Could not parse cql : '{value}' is not a type of content")
            accepted.add(fold(value))
        if name == "type":
            self.types |= accepted
        return lambda item: any(fold(value) in accepted for value in item.get(name, ())) == (operator in ("=", "in"))


def number_of(key: str) -> tuple[str, int]:
    """An issue's key as its order is: by project, then by number."""
    project, _, number = key.rpartition("-")
    return project, int(number)


def remaining(issue: Record) -> int | None:
    """The time an issue is thought to need still: the original estimate until something else is known."""
    return issue.get("remaining_estimate", issue.get("original_estimate"))


def time_spent(issue: Record) -> int | None:
    return sum(worklog["seconds"] for worklog in issue["worklogs"]) if "worklogs" in issue else None


class Atlassian(App):
    # The connector's schemas hold patterns and bounds, which ``tool`` checks.

    # The data and what it is derived from.

    def normalize_arguments(self, tool: Record, arguments: Record) -> Record:
        """As pydantic does for the connector, a number or a true or false given as its text is taken, and null for an
        argument whose default it is."""
        known, given = tool["inputSchema"]["properties"], {}
        if tool["name"] == "jira_add_comment" and "comment" in arguments and "body" not in arguments:
            arguments["body"] = arguments.pop("comment")
        for key, value in arguments.items():
            kind = known.get(key, {}).get("type")
            if kind == "integer" and isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]{1,18}", value.strip()):
                value = int(value)
            elif kind == "integer" and isinstance(value, float) and value.is_integer():
                value = int(value)
            elif kind == "boolean" and isinstance(value, str) and value.lower() in ("true", "false"):
                value = value.lower() == "true"
            elif (tool["name"], key) in NUMBER_IDS and type(value) is int and abs(value) < 10**18:
                value = str(value)
            if value is not None or key not in known or known[key].get("default", "") is not None:
                given[key] = value
        if has_controls(given):
            raise ToolError(f"Invalid arguments for tool {tool['name']}: a text holds a control character")
        return given

    def check_state(self) -> None:
        def need(held: Any, wrong: str) -> None:
            if not held:
                raise ValueError(f"the site's data: {wrong}")

        state = self.state
        need(not (found := problem(DATA, state, "the data", {})), found or "")
        need(not has_controls(state), "a text holds a control character")
        try:
            self.zone = ZoneInfo(state["time_zone"])
        except (KeyError, ValueError, OSError) as error:
            raise ValueError(f"the site's data: there is no time zone {state['time_zone']}") from error
        self.now = datetime.combine(self.today, time(), self.zone)

        def moment(text: str, where: str, later: bool = False) -> datetime:
            need(re.fullmatch(r"(19[89][0-9]|[2-8][0-9]{3})-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-][0-9]{2}:[0-9]{2})", text), f"{where}: {text} is not a time like 2026-03-02T09:00:00-06:00")
            try:
                value = when(text)
            except ValueError as error:
                raise ValueError(f"the site's data: {where}: {text} is not a time") from error
            need(later or value <= self.now, f"{where}: {text} is after the start of the run")
            return value

        def day(text: str, where: str) -> None:
            need(is_day(text), f"{where}: {text} is not a day like 2026-03-02")

        def one_line(text: str, where: str) -> None:
            need(text.strip() == text != "" and not re.search(r"[\n\r]", text), f"{where} has a name that is empty, has spaces around it or is not one line")

        def known(value: str | None, among: Any, where: str) -> None:
            need(value is None or value in among, f"{where}: there is no {value}")

        def different(values: Iterable[str], where: str) -> None:
            twice = [value for value, count in Counter(values).items() if count > 1]
            need(not twice, f"{where}: {twice} more than once")

        need(re.fullmatch(r"https://[a-z0-9.-]+", state["site"]), f"{state['site']} is not a site like https://acme.atlassian.net")
        self.users = {user["id"]: user for user in state["users"]}
        different((user["id"] for user in state["users"]), "users")
        different((fold(user["email"]) for user in state["users"]), "the users' emails")
        for user in state["users"]:
            need(re.fullmatch(r"[0-9a-f]{24}|[0-9]+:[0-9a-f][0-9a-f-]{7,}", user["id"]), f"{user['id']} is not an account id like 712020:0a1b2c3d-0001")
            one_line(user["name"], user["id"])
            need(re.fullmatch(r"[^@\s]+@[^@\s]+", user["email"]), f"{user['id']}: {user['email']} is not an email address")
        need(self.users.get(state["me"], {}).get("active", True) and state["me"] in self.users, "me is not an active user")

        # Every id but a person's is one of its own on the whole site, and those of Jira and Confluence are numbers.
        parts = [(kind, part) for kind in WITH_IDS for part in state.get(kind, [])]
        parts += [(f"{project['key']}'s {kind}", part) for project in state.get("projects", []) for kind in ("components", "versions") for part in project.get(kind, [])]
        parts += [(f"{owner.get('key', owner['id'])}'s {kind}", part) for owner in (*state.get("issues", []), *state.get("pages", [])) for kind in ("comments", "worklogs", "remote_links") for part in owner.get(kind, [])]
        for kind, part in parts:
            need(re.fullmatch("customfield_[0-9]{1,18}" if kind == "fields" else "[1-9][0-9]{0,17}", part["id"]), f"{kind}: {part['id']} is not an id")
        for kinds in WITH_IDS:
            different((part["id"] for kind, part in parts if kind == kinds), kinds)
        for ending in ("components", "versions", "comments", "worklogs", "remote_links"):
            different((part["id"] for kind, part in parts if kind.endswith(f"'s {ending}")), ending)
        self.ids = {part["id"] for _, part in parts}
        self.named: dict[str, dict[str, Record]] = {}
        for kind in ("issue_types", "statuses", "priorities", "resolutions", "link_types", "fields"):
            self.named[kind] = {part["name"]: part for part in state.get(kind, [])}
            different((fold(part["name"]) for part in state.get(kind, [])), kind)
            for part in state.get(kind, []):
                one_line(part["name"], kind)
        known(state.get("default_priority"), self.named["priorities"], "default_priority")
        need("default_priority" in state or not state.get("projects"), "a site with projects needs a default_priority")
        self.fields = {field["id"]: field for field in state.get("fields", [])}
        taken = {fold(name) for number, name, _, _ in SYSTEM_FIELDS} | {fold(number) for number, *_ in SYSTEM_FIELDS} | set(JQL_FIELDS) | set(EPIC_LINKS)
        for field in state.get("fields", []):
            need(field["id"] != SPRINT and fold(field["name"]) not in taken, f"{field['name']}: Jira has this field itself")
            need((field["type"] in ("option", "options")) == bool(field.get("options")), f"{field['name']}: options belong to a field of options")
            different(map(fold, field.get("options", [])), field["name"])

        self.projects = {project["key"]: project for project in state.get("projects", [])}
        different((project["key"] for project in state.get("projects", [])), "projects")
        # A version's project, its place among its project's, and itself.
        self.versions: dict[str, tuple[str, int, Record]] = {}
        for key, project in self.projects.items():
            need(re.fullmatch("[A-Z][A-Z0-9_]+", key), f"{key} is not a project's key")
            one_line(project["name"], key)
            known(project["lead"], self.users, key)
            known(project["initial_status"], self.named["statuses"], key)
            for kind in project["issue_types"]:
                known(kind, self.named["issue_types"], key)
            different(project["issue_types"], key)
            need(project["issue_types"], f"{key} has no issue types")
            need(all(re.fullmatch("[1-9][0-9]{0,17}", transition["id"]) for transition in project["transitions"]), f"{key}: a transition's id is not a number")
            different((transition["id"] for transition in project["transitions"]), f"{key}'s transitions")
            for transition in project["transitions"]:
                where = f"{key}'s transition {transition['name']}"
                one_line(transition["name"], where)
                for status in (transition["to"], *transition.get("from", [])):
                    known(status, self.named["statuses"], where)
                known(transition.get("resolution"), self.named["resolutions"], where)
                need(self.named["statuses"][transition["to"]]["category"] == "Done" or not {"resolution"} & {*transition, *transition.get("screen", [])}, f"{where}: only a Done status has a resolution")
                for field in transition.get("screen", []):
                    known(field, {"resolution", "assignee", "fixVersions", "priority", "duedate", "labels", "components", *self.fields}, where)
                known(next(iter(set(transition.get("required", [])) - set(transition.get("screen", []))), None), (), f"{where}, whose required fields are on its screen")
            for kind in ("components", "versions"):
                different((fold(part["name"]) for part in project.get(kind, [])), f"{key}'s {kind}")
                for part in project.get(kind, []):
                    one_line(part["name"], f"{key}'s {kind}")
                    known(part.get("lead"), self.users, f"{key}'s {part['name']}")
                    for field in ("start_date", "release_date"):
                        if field in part:
                            day(part[field], f"{key}'s {part['name']}")
            self.versions |= {version["id"]: (key, place, version) for place, version in enumerate(project.get("versions", []))}

        self.boards = {board["id"]: board for board in state.get("boards", [])}
        for board in self.boards.values():
            one_line(board["name"], f"board {board['id']}")
            known(board["project"], self.projects, f"board {board['name']}")
        self.sprints = {sprint["id"]: sprint for sprint in state.get("sprints", [])}
        for sprint in self.sprints.values():
            where = f"sprint {sprint['name']}"
            one_line(sprint["name"], where)
            known(sprint["board"], self.boards, where)
            need(self.boards[sprint["board"]]["type"] == "scrum", f"{where} is on a board that has no sprints")
            dates = [moment(sprint[key], where, later=True) for key in ("start", "end") if key in sprint]
            need(sprint["state"] == "future" or len(dates) == 2, f"{where} has begun without a start and an end")
            need(len(dates) < 2 or dates[0] < dates[1], f"{where} ends before it starts")
            need(("completed" in sprint) == (sprint["state"] == "closed"), f"{where}: a closed sprint has the time it was completed, and only that")
            if "completed" in sprint:
                # By the day: the run's now is the midnight its day begins with.
                need(dates[0].astimezone(self.zone).date() <= moment(sprint["completed"], where).astimezone(self.zone).date(), f"{where} was completed before it started")
            need(sprint["state"] != "active" or not self.is_later(sprint["start"]), f"{where} is active before the day it starts")
        different((sprint["board"] for sprint in self.sprints.values() if sprint["state"] == "active"), "the boards of the active sprints")

        self.issues = {issue["key"]: issue for issue in state.get("issues", [])}
        different((issue["key"] for issue in state.get("issues", [])), "issues")
        for key, issue in self.issues.items():
            project = self.projects.get(key.rpartition("-")[0])
            need(project and re.fullmatch("[1-9][0-9]{0,9}", key.rpartition("-")[2]), f"issue {key}: its key is not a project's with a number")
            need(int(key.rpartition("-")[2]) <= project.get("last_number", 10**10), f"issue {key} is after its project's last_number")
            known(issue["type"], project["issue_types"], key)
            known(issue["status"], {project["initial_status"], *(status for transition in project["transitions"] for status in (transition["to"], *transition.get("from", [])))}, f"{key}, by its project's workflow")
            known(issue["priority"], self.named["priorities"], key)
            for person in (issue["reporter"], issue.get("creator"), issue.get("assignee")):
                known(person, self.users, key)
            need(moment(issue["created"], key) <= moment(issue["updated"], key), f"{key} was changed before it was made")
            need(("resolution" in issue) == ("resolved" in issue), f"{key}: a resolution comes with the time it was resolved")
            if "resolution" in issue:
                known(issue["resolution"], self.named["resolutions"], key)
                need(moment(issue["created"], key) <= moment(issue["resolved"], key), f"{key} was resolved before it was made")
                need(self.named["statuses"][issue["status"]]["category"] == "Done", f"{key} has a resolution in a status that is not done")
            for name, value in issue.items():
                try:
                    if name in ("summary", "labels", "description"):
                        need(self.taken(name, value) == value, f"{key}: its {name} is not as Jira keeps it")
                except Fault as fault:
                    raise ValueError(f"the site's data: {key}: {fault}") from fault
                need(value != [] and value != "" and value != {}, f"{key}: an empty {name} is left out")
            if "due" in issue:
                day(issue["due"], key)
            for name, kind in (("components", "components"), ("versions", "versions"), ("fix_versions", "versions")):
                different(issue.get(name, []), key)
                for value in issue.get(name, []):
                    known(value, [part["name"] for part in project.get(kind, [])], key)
            for field, value in issue.get("custom", {}).items():
                known(field, self.fields, key)
                if self.fields[field]["type"] == "user":
                    need(isinstance(value, str) and value in self.users, f"{key}: {field} is not a person's account id")
                    continue
                try:
                    need(self.own_value(self.fields[field], value) == value, f"{key}: {field} is not as Jira keeps it")
                except Fault as fault:
                    raise ValueError(f"the site's data: {key}: {fault}") from fault
            different(issue.get("sprints", []), key)
            for sprint in issue.get("sprints", []):
                known(sprint, self.sprints, key)
            need(sum(self.sprints[sprint]["state"] != "closed" for sprint in issue.get("sprints", [])) < 2, f"{key} is in two sprints that are not closed")
            for estimate in ("original_estimate", "remaining_estimate"):
                need(0 <= issue.get(estimate, 0) < 10**10, f"{key}: its {estimate} is out of range")
            for comment in issue.get("comments", []):
                known(comment["author"], self.users, key)
                need(comment["body"].strip(), f"{key}: comment {comment['id']} is empty")
                need(moment(issue["created"], key) <= moment(comment["created"], key) <= moment(comment["updated"], key), f"{key}: comment {comment['id']} is older than the issue, or was changed before it was made")
            for worklog in issue.get("worklogs", []):
                known(worklog["author"], self.users, key)
                moment(worklog["started"], key, later=True)
                moment(worklog["created"], key)
                need(0 < worklog["seconds"] < 10**10, f"{key}: worklog {worklog['id']} has no time")
            for link in issue.get("remote_links", []):
                need(is_address(link["url"]) and link["title"], f"{key}: remote link {link['id']} has no address or no title")
        for key, issue in self.issues.items():
            known(issue.get("parent"), self.issues, key)
            try:
                self.check_parent(self.projects[key.rpartition("-")[0]], issue["type"], issue.get("parent"))
                need("sprints" not in issue or self.level(issue) >= 0, f"{key}: a subtask is in its parent's sprint, not one of its own")
            except Fault as fault:
                raise ValueError(f"the site's data: {key}: {fault}") from fault
        for link in state.get("links", []):
            known(link["type"], self.named["link_types"], f"link {link['id']}")
            for end in ("inward", "outward"):
                known(link[end], self.issues, f"link {link['id']}")
            need(link["inward"] != link["outward"], f"link {link['id']} is of an issue with itself")
        different((f"{link['inward']} {link['type']} {link['outward']}" for link in state.get("links", [])), "links")

        self.spaces = {space["key"]: space for space in state.get("spaces", [])}
        different((fold(space["key"]) for space in state.get("spaces", [])), "spaces")
        self.pages = {page["id"]: page for page in state.get("pages", [])}
        # The page a comment is on, and the comment.
        self.comments = {comment["id"]: (page, comment) for page in self.pages.values() for comment in page.get("comments", [])}
        for space in self.spaces.values():
            one_line(space["name"], f"space {space['key']}")
            need(re.fullmatch("~?[A-Za-z0-9]+", space["key"]), f"{space['key']} is not a space's key")
            known(space.get("homepage"), [page["id"] for page in self.pages.values() if page["space"] == space["key"]], f"space {space['key']}")
        for page in self.pages.values():
            where = f"page {page['id']}"
            known(page["space"], self.spaces, where)
            known(page["author"], self.users, where)
            need(page.get("parent") is None or page["parent"] in self.pages and self.pages[page["parent"]]["space"] == page["space"], f"{where}: its parent is not in its space")
            need(page["versions"] and page["versions"][-1]["title"] == page["title"], f"{where}: its last version has another title")
            last = (0, moment(page["created"], where))
            for version in page["versions"]:
                this = (version["number"], moment(version["created"], where))
                need(last[0] < this[0] and last[1] <= this[1], f"{where}: its versions are not in order")
                need(version["number"] != 1 or (version["author"], this[1]) == (page["author"], last[1]), f"{where}: its first version is not its author's, when it was made")
                last = this
                known(version["author"], self.users, where)
                need(version["title"].strip() == version["title"] and 0 < len(version["title"]) <= 255, f"{where}: a title is empty, too long or has spaces around it")
                self.stored(version["body"], where)
            for label in page.get("labels", []):
                need(is_label(label), f"{where}: {label} is not a label")
            different(page.get("labels", []), where)
            earlier: dict[str, Record] = {}
            for comment in page.get("comments", []):
                known(comment["author"], self.users, where)
                need(moment(page["created"], where) <= moment(comment["created"], where), f"{where}: comment {comment['id']} is older than the page")
                need(comment["body"].strip(), f"{where}: comment {comment['id']} is empty")
                self.stored(comment["body"], where)
                need("parent" not in comment or comment["parent"] in earlier and not {"selection", "resolved"} & {*comment}, f"{where}: comment {comment['id']} answers none before it")
                earlier[comment["id"]] = comment
        different((f"{page['space']} {fold(page['title'])}" for page in self.pages.values()), "titles in one space")
        for page in self.pages.values():
            need(page["id"] not in self.above(page)[1:] and len(self.above(page)) <= len(self.pages), f"page {page['id']} is under itself")

    def stored(self, body: str, where: str) -> None:
        try:
            storage(body)
        except Fault as fault:
            raise ValueError(f"the site's data: {where}: {fault}") from fault

    def above(self, page: Record) -> list[str]:
        """The ids of the page and of those it is under, the nearest first; one more than all pages when they go around."""
        found = [page["id"]]
        while (parent := self.pages[found[-1]].get("parent")) and len(found) <= len(self.pages):
            found.append(parent)
        return found

    def new_id(self) -> str:
        while (found := str(100000 + self.new_number())) in self.ids:
            pass
        return found

    @property
    def stamp(self) -> str:
        return self.now.isoformat()

    def position(self, kind: str, name: str) -> int:
        return list(self.named[kind]).index(name)

    def project_of(self, issue: Record) -> Record:
        return self.projects[issue["key"].rpartition("-")[0]]

    def creator(self, issue: Record) -> str:
        return issue.get("creator", issue["reporter"])

    def sprints_of(self, issue: Record) -> list[str]:
        """The sprints an issue is or was in: a subtask's are its parent's."""
        return (self.issues[issue["parent"]] if self.level(issue) < 0 else issue).get("sprints", [])

    def is_later(self, moment: str) -> bool:
        """Whether a moment is after the run's date."""
        return when(moment).astimezone(self.zone).date() > self.today

    def level(self, issue: Record) -> int:
        return self.named["issue_types"][issue["type"]]["level"]

    def version_ids(self, issue: Record, field: str) -> list[str]:
        return [version["id"] for version in self.project_of(issue).get("versions", []) if version["name"] in issue.get(field, [])]

    def version_orders(self, issue: Record, field: str) -> list[tuple[str, int]]:
        return [self.versions[version][:2] for version in self.version_ids(issue, field)]

    def project_named(self, value: str, name: str) -> Record:
        """The project of a key, an id or a name, in a query."""
        for matches in (lambda project: project["key"] == value.upper(), lambda project: value == project["id"] or fold(value) == fold(project["name"])):
            if found := next(filter(matches, self.projects.values()), None):
                return found
        raise Fault(f"The value '{value}' does not exist for the field '{name}'.")

    def known_user(self, value: str) -> str | None:
        """The person a query names by account id, name or email address."""
        if value in self.users:
            return value
        return next((user["id"] for user in self.users.values() if fold(value) in (fold(user["name"]), fold(user["email"]))), None)

    def account(self, value: str) -> str:
        """The person a tool's argument names: by account id, then by the whole name or email, then by how one begins."""
        value = value.removeprefix("accountid:").strip()
        if value in self.users:
            return value
        active = [user for user in self.users.values() if user.get("active", True)]
        for matches in (lambda user: fold(value) in (fold(user["name"]), fold(user["email"])), lambda user: any(part.startswith(fold(value)) for part in (fold(user["name"]), *fold(user["name"]).split(), fold(user["email"])))):
            if value and (found := next(filter(matches, active), None)):
                return found["id"]
        raise Fault(f"Could not find account ID for user: {value}")

    def assignable(self, value: Any) -> str | None:
        """The person to assign, as the connector reads one: a name, an email or an id, an object with an accountId, or none."""
        if value is None or value == "":
            return None
        if isinstance(value, dict):
            value = value.get("accountId") or value.get("account_id")
            if not isinstance(value, str):
                raise Fault("Cloud assignee dict must include accountId or account_id")
        if not isinstance(value, str):
            raise Fault(f"assignee: {json.dumps(value)} is not a person")
        person = self.account(value)
        if not self.users[person].get("active", True):
            raise Fault(f"User '{value}' cannot be assigned issues.")
        return person

    def issue(self, key: str, message: str = "Issue does not exist or you do not have permission to see it.") -> Record:
        if key not in self.issues:
            raise Fault(message.format(key=key))
        return self.issues[key]

    # Jira's fields, as they are given.

    def field_id(self, name: str) -> str | None:
        """The field a tool's argument names, by its id or its name."""
        known = [(number, title) for number, title, *_ in SYSTEM_FIELDS] + [(field["id"], field["name"]) for field in self.fields.values()]
        return next((number for number, _ in known if number.lower() == name.lower()), None) or next((number for number, title in known if title.lower() == name.lower()), None)

    def taken(self, name: str, value: Any) -> Any:
        """The value of a text field or the labels as Jira keeps it."""
        if name == "summary":
            if not isinstance(value, str) or not value.strip():
                raise Fault("summary: You must specify a summary of the issue.")
            if re.search(r"[\n\r]", value.strip()):
                raise Fault("summary: The summary is invalid because it contains newline characters.")
            if len(value.strip()) > 255:
                raise Fault("summary: Summary must be less than 255 characters.")
            return value.strip()
        if name == "description":
            if value is not None and not isinstance(value, str):
                raise Fault("description: Operation value must be a string")
            if value and len(value) > 32767:
                raise Fault("description: The entered text is too long. It exceeds the allowed limit of 32,767 characters.")
            return value if value and value.strip() else None
        value = split(value) if isinstance(value, str) else [] if value is None else value
        if not isinstance(value, list) or not all(isinstance(label, str) and label for label in value):
            raise Fault(f"{name}: {json.dumps(value)} is not a list of labels")
        if spaced := next((label for label in value if re.search(r"\s", label)), None):
            raise Fault(f"{name}: The label '{spaced}' contains spaces which is invalid.")
        if any(len(label) > 255 for label in value):
            raise Fault(f"{name}: a label has more than 255 characters")
        return list(dict.fromkeys(value))

    def chosen(self, parts: list[Record], value: Any, name: str) -> Record:
        """The one of ``parts`` that a name, or an object with a name or an id, names."""
        key = "id" if isinstance(value, dict) and value.get("id") is not None else "name"
        wanted = value.get(key) if isinstance(value, dict) else value
        if isinstance(wanted, str | int) and not isinstance(wanted, bool):
            for part in parts:
                if fold(str(wanted)) == fold(part[key]):
                    return part
        raise Fault(f"{name}: {json.dumps(value, ensure_ascii=False)} is not valid: there is none of that name or id")

    def own_value(self, field: Record, value: Any) -> Any:
        """The value of one of the site's own fields as it is kept: a Fault when it is not of the field's type."""
        name, kind = field["name"], field["type"]
        if value is None or value == "" or value == []:
            return None
        if kind == "number":
            if isinstance(value, bool) or not isinstance(value, int | float) or not abs(value) < 10**15:
                raise Fault(f"{name}: Operation value must be a number")
            return value
        if kind in ("option", "options"):
            values = [value] if kind == "option" else split(value) if isinstance(value, str) else value
            if not isinstance(values, list):
                raise Fault(f"{name}: {json.dumps(value)} is not a list of options")
            found = []
            for option in values:
                wanted = option.get("value") if isinstance(option, dict) else option
                match = next((known for known in field["options"] if isinstance(wanted, str) and fold(known) == fold(wanted)), None)
                if match is None:
                    raise Fault(f"{name}: Option {json.dumps(option, ensure_ascii=False)} is not valid. The options are: {', '.join(field['options'])}")
                found.append(match)
            return found[0] if kind == "option" else list(dict.fromkeys(found))
        if kind == "labels":
            return self.taken(name, value) or None
        if kind == "user":
            return self.assignable(value)
        if not isinstance(value, str) or kind == "text" and (len(value) > 255 or re.search(r"[\n\r]", value)):
            raise Fault(f"{name}: Operation value must be a string" + (" of one line and at most 255 characters" if kind == "text" else ""))
        if kind == "date" and not is_day(value):
            raise Fault(f'{name}: Operation value must be a string in the format "yyyy-MM-dd"')
        if len(value) > 32767:
            raise Fault(f"{name}: The entered text is too long. It exceeds the allowed limit of 32,767 characters.")
        return value

    def changes(self, given: Record, project: Record, kind: str, screen: Iterable[str] = ()) -> Record:
        """What the fields ``given`` set in an issue of ``project`` and of the type ``kind``, by the data's names: a
        Fault when one of them cannot be. ``screen`` holds the fields of the transition they are given with."""
        found: Record = {}
        for name, value in given.items():
            if name.lower() in EPIC_LINKS:
                name = "parent"
            field = self.field_id(name)
            if field is None:
                raise Fault(f"{name}: Field '{name}' cannot be set. It is not on the appropriate screen, or unknown.")
            if field in ("project", "created", "updated", "resolutiondate", "comment", "worklog", "issuelinks", "subtasks", "status") or (field == "resolution" or screen) and field not in screen:
                raise Fault(f"{field}: Field '{field}' cannot be set. It is not on the appropriate screen, or unknown.")
            if field in self.fields:
                found.setdefault("custom", {})[field] = self.own_value(self.fields[field], value)
            elif field in ("summary", "description", "labels"):
                found[field] = self.taken(field, value)
            elif field == "assignee":
                try:
                    found[field] = self.assignable(value)
                except Fault as fault:
                    raise Fault(f"Could not resolve assignee: {fault}") from fault
            elif field == "reporter":
                found[field] = self.assignable(value)
                if not found[field]:
                    raise Fault("reporter: Reporter is required.")
            elif field in ("priority", "resolution"):
                found[field] = self.chosen(self.state.get({"priority": "priorities", "resolution": "resolutions"}[field], []), value, field)["name"]
            elif field == "issuetype":
                found["type"] = self.chosen([self.named["issue_types"][known] for known in project["issue_types"]], value, field)["name"]
                if self.named["issue_types"][found["type"]]["level"] != self.named["issue_types"][kind]["level"]:
                    raise Fault("issuetype: The issue type selected is invalid.")
            elif field in ("components", "fixVersions", "versions"):
                if value is not None and not isinstance(value, list):
                    raise Fault(f"{field}: {json.dumps(value)} is not a list")
                parts = project.get("components" if field == "components" else "versions", [])
                names = [self.chosen(parts, item, field)["name"] for item in value or []]
                found[{"fixVersions": "fix_versions"}.get(field, field)] = list(dict.fromkeys(names))
            elif field == "duedate":
                if value and not (isinstance(value, str) and is_day(value)):
                    raise Fault('duedate: Operation value must be a string in the format "yyyy-MM-dd"')
                found["due"] = value or None
            elif field == "timetracking":
                if not isinstance(value, dict) or set(value) - {"originalEstimate", "remainingEstimate"}:
                    raise Fault("timetracking: expected an object with originalEstimate, remainingEstimate or both")
                for key, attribute in (("originalEstimate", "original_estimate"), ("remainingEstimate", "remaining_estimate")):
                    if key in value:
                        found[attribute] = duration(value[key], key)
            elif field == SPRINT:
                value = value.get("id") if isinstance(value, dict) else value
                if value is not None and (isinstance(value, bool) or not isinstance(value, int | str) or str(value) not in self.sprints):
                    raise Fault(f"{field}: The Sprint (id): {json.dumps(value)} is not valid.")
                found["sprint"] = None if value is None else str(value)
            else:
                value = value.get("key") or value.get("id") if isinstance(value, dict) else value
                parent = next((issue["key"] for issue in self.issues.values() if value in (issue["key"], issue["id"])), None)
                if value and not parent:
                    raise Fault("parent: Could not find issue by id or key.")
                found["parent"] = parent
        return found

    def check_parent(self, project: Record, kind: str, parent: str | None) -> None:
        level = self.named["issue_types"][kind]["level"]
        if level < 0 and not parent:
            raise Fault("Issue type is a sub-task but parent issue key or id not specified. Please provide a 'parent' parameter with the parent issue key.")
        if parent and self.level(self.issues[parent]) != level + 1 or level < 0 and self.project_of(self.issues[parent]) is not project:
            raise Fault("parent: Given parent issue does not belong to appropriate hierarchy.")

    def write(self, issue: Record, changes: Record) -> None:
        """Makes changes that ``changes`` found and check_parent allows."""
        for name, value in changes.items():
            if name == "custom":
                custom = issue.setdefault("custom", {})
                for field, inner in value.items():
                    put(custom, field, inner)
                if not custom:
                    del issue["custom"]
            elif name == "sprint":
                self.enter(issue, value)
            else:
                put(issue, name, value)
        if "original_estimate" in changes and "remaining_estimate" not in issue:
            issue["remaining_estimate"] = max(0, issue["original_estimate"] - (time_spent(issue) or 0))
        issue["updated"] = self.stamp

    def check_sprint(self, sprint: str | None, level: int) -> None:
        if sprint and self.sprints[sprint]["state"] == "closed":
            raise Fault("Issues can only be moved to open or active sprints.")
        if level < 0:
            raise Fault("A sub-task cannot be moved to a sprint or the backlog without its parent.")

    def enter(self, issue: Record, sprint: str | None) -> None:
        """Takes the issue out of the sprint it is in, but the closed ones it has been in, and into another."""
        put(issue, "sprints", [past for past in issue.get("sprints", []) if self.sprints[past]["state"] == "closed"] + ([sprint] if sprint else []))
        issue["updated"] = self.stamp

    def comment(self, issue: Record, body: str) -> Record:
        if not body.strip():
            raise Fault("Comment body can not be empty!")
        if len(body) > 32767:
            raise Fault("The entered text is too long. It exceeds the allowed limit of 32,767 characters.")
        issue.setdefault("comments", []).append(comment := {"id": self.new_id(), "author": self.state["me"], "body": body, "created": self.stamp, "updated": self.stamp})
        issue["updated"] = self.stamp
        return comment

    def log(self, issue: Record, seconds: int, comment: str | None, started: str | None, estimate: int | None = None) -> Record:
        """Logs time, which is taken off the remaining estimate unless a new one is given."""
        if not 0 < seconds < 10**9:
            raise Fault("Worklog must have a time spent of more than none and less than 30 years.")
        begun = self.now
        if started:
            begun = self.instant(started)
            if not begun:
                raise Fault("started: Invalid date format. Please enter the date in the format \"yyyy-MM-dd'T'HH:mm:ss.SSSZ\".")
        issue.setdefault("worklogs", []).append(worklog := {"id": self.new_id(), "author": self.state["me"], "seconds": seconds, "started": begun.isoformat(timespec="seconds"), "created": self.stamp})
        put(worklog, "comment", comment)
        if estimate is not None:
            issue["remaining_estimate"] = estimate
        elif (left := remaining(issue)) is not None:
            issue["remaining_estimate"] = max(0, left - seconds)
        issue["updated"] = self.stamp
        return worklog

    def instant(self, text: str, zone: Any = None) -> datetime | None:
        """The time an ISO 8601 text names, in the site's time zone; without an offset, in ``zone`` or none."""
        try:
            value = datetime.fromisoformat(text.strip())
            value = value if value.tzinfo else value.replace(tzinfo=zone) if zone else None
            value = value.astimezone(self.zone).replace(microsecond=0) if value else None
            # As a sprint's dates are kept in UTC, both years count.
            return value if value and 1980 < value.year < 8999 else None
        except (ValueError, OverflowError):
            return None

    # Jira's answers.

    def jira_time(self, text: str) -> str:
        return when(text).astimezone(self.zone).strftime("%Y-%m-%dT%H:%M:%S.000%z")

    def spaced_time(self, text: str) -> str:
        return str(when(text).astimezone(self.zone))

    def shown_time(self, text: str) -> str:
        return when(text).astimezone(self.zone).strftime("%Y-%m-%d %H:%M:%S %Z")

    def person(self, account: str) -> Record:
        user = self.users[account]
        return {"account_id": account, "display_name": user["name"], "name": user["name"], "email": user["email"], "avatar_url": None}

    def status(self, name: str) -> Record:
        """A status as Jira gives it inside other things."""
        status = self.named["statuses"][name]
        number, key, _ = CATEGORIES[status["category"]]
        return {"id": status["id"], "name": name, "statusCategory": {"id": number, "key": key, "name": status["category"]}}

    def related(self, key: str) -> Record:
        """An issue as Jira gives it inside another: its parent or a subtask."""
        issue = self.issues[key]
        kind = self.named["issue_types"][issue["type"]]
        return {
            "id": issue["id"], "key": key, "self": self.address(issue),
            "fields": {
                "summary": issue["summary"], "status": self.status(issue["status"]), "priority": {"id": self.named["priorities"][issue["priority"]]["id"], "name": issue["priority"]},
                "issuetype": {"id": kind["id"], "name": kind["name"], "subtask": kind["level"] < 0},
            },
        }

    def address(self, issue: Record) -> str:
        return f"{self.state['site']}/rest/api/2/issue/{issue['id']}"

    def link_type(self, name: str) -> Record:
        kind = self.named["link_types"][name]
        return {"id": kind["id"], "name": name, "inward": kind["inward"], "outward": kind["outward"], "self": f"{self.state['site']}/rest/api/2/issueLinkType/{kind['id']}"}

    def links(self, key: str) -> list[Record]:
        found = []
        for link in self.state.get("links", []):
            for end, other in (("inward", "outward"), ("outward", "inward")):
                if link[end] == key:
                    issue = self.issues[link[other]]
                    fields = {"summary": issue["summary"], "status": self.status_shown(issue), "priority": {"name": issue["priority"]}, "issuetype": {"name": issue["type"]}}
                    found.append({"id": link["id"], "type": self.link_type(link["type"]), f"{other}_issue": {"id": issue["id"], "key": issue["key"], "self": self.address(issue), "fields": fields}})
        return found

    def status_shown(self, issue: Record) -> Record:
        category = self.named["statuses"][issue["status"]]["category"]
        return {"name": issue["status"], "category": category, "color": CATEGORIES[category][2]}

    def sprint_shown(self, sprint: Record) -> Record:
        shown = {"id": sprint["id"], "name": sprint["name"], "state": sprint["state"], "goal": sprint.get("goal")}
        return {key: value for key, value in (shown | {"start_date": zulu(sprint.get("start")), "end_date": zulu(sprint.get("end"))}).items() if value}

    def own_shown(self, field: Record, value: Any) -> Any:
        return {"accountId": value, "displayName": self.users[value]["name"], "emailAddress": self.users[value]["email"]} if field["type"] == "user" and value else value

    def comment_shown(self, comment: Record) -> Record:
        return {"id": comment["id"], "body": comment["body"], "author": self.person(comment["author"]), "created": self.jira_time(comment["created"]), "updated": self.jira_time(comment["updated"])}

    def worklog_shown(self, worklog: Record) -> Record:
        return {
            "id": worklog["id"], "comment": worklog.get("comment", ""), "created": self.spaced_time(worklog["created"]), "updated": self.spaced_time(worklog["created"]),
            "started": self.spaced_time(worklog["started"]), "time_spent": spelled(worklog["seconds"]), "time_spent_seconds": worklog["seconds"], "author": self.users[worklog["author"]]["name"],
        }

    def shown(self, issue: Record, fields: list[str] | None, comments: int = 100, expand: str | None = None, by_name: bool = False) -> Record:
        """An issue with ``fields``, or all when None; the site's own fields under their names when ``by_name``, and with
        them when ``expand`` asks for names."""
        project = self.project_of(issue)
        tracking = {"original_estimate": issue.get("original_estimate"), "remaining_estimate": remaining(issue), "time_spent": time_spent(issue)}
        known: list[tuple[str, str, Any]] = [
            ("summary", "summary", issue["summary"]), ("url", "url", self.address(issue)), ("", "browse_url", f"{self.state['site']}/browse/{issue['key']}"),
            ("description", "description", issue.get("description")), ("status", "status", self.status_shown(issue)), ("issuetype", "issue_type", {"name": issue["type"]}),
            ("priority", "priority", {"name": issue["priority"]}), ("project", "project", self.project_shown(project)),
            ("resolution", "resolution", {"name": issue["resolution"], "id": self.named["resolutions"][issue["resolution"]]["id"]} if "resolution" in issue else None),
            ("duedate", "duedate", issue.get("due")), ("resolutiondate", "resolutiondate", self.jira_time(issue["resolved"]) if "resolved" in issue else None),
            ("parent", "parent", self.related(issue["parent"]) if "parent" in issue else None),
            ("subtasks", "subtasks", [self.related(child["key"]) for child in self.issues.values() if child.get("parent") == issue["key"] and self.level(child) < 0]),
            ("assignee", "assignee", self.person(issue["assignee"]) if "assignee" in issue else {"display_name": "Unassigned"}), ("reporter", "reporter", self.person(issue["reporter"])),
            ("labels", "labels", issue.get("labels")), ("components", "components", issue.get("components")), ("fixVersions", "fix_versions", issue.get("fix_versions")), ("versions", "versions", issue.get("versions")),
            ("timetracking", "timetracking", {key: spelled(value) for key, value in tracking.items() if value is not None}),
            ("created", "created", self.shown_time(issue["created"])), ("updated", "updated", self.shown_time(issue["updated"])),
            ("comment", "comments", [self.comment_shown(comment) for comment in issue.get("comments", [])[-comments:]] if comments else []), ("issuelinks", "issuelinks", self.links(issue["key"])),
        ]
        shown = {"id": issue["id"], "key": issue["key"]}
        shown |= {key: value for field, key, value in known if value and (fields is None or not field or field in fields)}
        sprints = [{"id": int(sprint["id"]), "name": sprint["name"], "state": sprint["state"], "boardId": int(sprint["board"])} for sprint in (self.sprints[number] for number in self.sprints_of(issue))]
        own = [(SPRINT, "Sprint", sprints or None)] + [(field["id"], field["name"], self.own_shown(field, issue.get("custom", {}).get(field["id"]))) for field in self.fields.values()]
        wanted = [field.lower() for field in fields or []]
        for number, name, value in own:
            if fields is None or number in wanted or name.lower() in wanted:
                shown |= {name: {"value": value, "field_id": number}} if by_name and name not in shown else {number: {"value": value} | ({"name": name} if "names" in split(expand) else {})}
        return shown

    def project_shown(self, project: Record) -> Record:
        shown = {"key": project["key"], "name": project["name"], "description": project.get("description"), "category": project.get("category")}
        return {key: value for key, value in shown.items() if value} | {"lead": self.person(project["lead"])}

    def schema(self, field: str, kind: str) -> Record:
        if field in self.fields:
            return CUSTOM[kind] | {"customId": int(field.removeprefix("customfield_"))}
        if field == SPRINT:
            return {"type": "array", "items": "json", "custom": "com.pyxis.greenhopper.jira:gh-sprint", "customId": 10020}
        return {"type": kind, **({"items": ITEMS[field]} if field in ITEMS else {}), "system": field}

    def requested(self, fields: str, expand: str | None) -> list[str] | None:
        """The fields asked for, or None for all."""
        for asked in split(expand):
            if asked in ("changelog", "renderedFields"):
                raise unsupported(f"Expanding '{asked}'")
        return None if fields.strip() == "*all" else split(fields)

    # Jira's tools.

    @tool
    def jira_get_user_profile(self, user_identifier: str, expand: str | None) -> str:
        if expand:
            raise unsupported(f"Expanding '{expand}'")
        try:
            person = self.state["me"] if user_identifier.lower() == "me" else self.account(user_identifier)
        except Fault:
            told = f"Could not resolve email '{user_identifier}' to a valid account ID for Jira Cloud." if "@" in user_identifier else f"Could not determine how to look up user '{user_identifier}'."
            raise failed({"success": False, "error": told, "user_identifier": user_identifier}) from None
        return answer({"success": True, "user": self.person(person)})

    @tool
    def jira_search_assignable_users(self, query: str, project_key: str | None, issue_key: str | None, limit: int) -> str:
        wrong = None
        if bool(project_key) == bool(issue_key):
            wrong = "Exactly one of project_key or issue_key must be provided."
        elif project_key and project_key not in self.projects:
            wrong = f"No project could be found with key '{project_key}'."
        elif issue_key and issue_key not in self.issues:
            wrong = f"Issue '{issue_key}' does not exist or you do not have permission to see it."
        if wrong:
            raise failed({"success": False, "error": wrong, "query": query})
        found = [self.person(user["id"]) for user in self.users.values() if user.get("active", True) and (fold(query) in fold(user["name"]) or fold(query) in fold(user["email"]))]
        return answer({"success": True, "count": len(found[:limit]), "users": found[:limit]})

    @tool
    def jira_get_issue(
        self, issue_key: str, fields: str, expand: str | None, comment_limit: int, properties: str | None, update_history: bool, include: str | None, epic_summary_children: bool,
        max_epic_children: int, use_display_names: bool,
    ) -> str:
        sections = {{"comment": "comments", "worklog": "worklogs"}.get(section.casefold(), section.casefold()) for section in split(include)}
        if "all" in sections or sections & {"watchers", "changelog"}:
            raise unsupported(f"Including {', '.join(sorted(sections & {'all', 'watchers', 'changelog'}))}, with the watchers and the changelog,")
        if properties:
            raise unsupported("Returning issue properties")
        wanted = self.requested(fields, expand)
        if wanted is not None and (sorted(wanted) == DEFAULT_FIELDS and comment_limit or "comments" in sections):
            wanted.append("comment")
        issue = self.issue(issue_key, "Issue {key} not found. Verify the issue key and project access.")
        found = self.shown(issue, wanted, comment_limit, expand, use_display_names)
        if "comments" in sections:
            found.setdefault("comments", [])
        if "remote_links" in sections:
            found["remote_links"] = [
                {"id": int(link["id"]), "self": f"{self.address(issue)}/remotelink/{link['id']}", **({"relationship": link["relationship"]} if "relationship" in link else {}),
                 "object": {"url": link["url"], "title": link["title"], **({"summary": link["summary"]} if "summary" in link else {}), "icon": {"url16x16": link["icon"], "title": link["title"]} if "icon" in link else {}}}
                for link in issue.get("remote_links", [])
            ]
        if "transitions" in sections:
            found["transitions"] = [self.transition_shown(transition) for transition in self.transitions(issue)]
        if "worklogs" in sections:
            found["worklogs"] = [self.worklog_shown(worklog) for worklog in issue.get("worklogs", [])]
        if "epic_summary" in sections:
            found["epic_summary"] = self.epic_summary(issue, epic_summary_children, max_epic_children) if self.level(issue) == 1 else {"applicable": False, "reason": "not_epic"}
        return answer(found)

    def epic_summary(self, epic: Record, listed: bool, limit: int) -> Record:
        children = self.newest(child for child in self.issues.values() if child.get("parent") == epic["key"])
        cut, children = len(children) > limit, children[:limit]
        done = sum(self.named["statuses"][child["status"]]["category"] == "Done" for child in children)
        found = {
            "total_children": len(children), "by_status": dict(Counter(child["status"] for child in children)), "by_assignee": dict(Counter(child.get("assignee", "unassigned") for child in children)),
            "assignee_names": {child["assignee"]: self.users[child["assignee"]]["name"] for child in children if "assignee" in child}, "by_type": dict(Counter(child["type"] for child in children)),
            "completion_percentage": None if cut else round(done / len(children) * 100, 1) if children else 0.0, "partial": cut, "truncated": cut,
        }
        if cut:
            found["reason"] = "truncated"
        if listed:
            found["children"] = [{"key": child["key"], "status": child["status"], "assignee": self.users[child["assignee"]]["name"] if "assignee" in child else "Unassigned"} for child in children]
        return found | {"applicable": True}

    def newest(self, issues: Iterable[Record]) -> list[Record]:
        return sorted(issues, key=lambda issue: int(issue["id"]), reverse=True)

    def found(self, jql: str, issues: list[Record], bounded: bool = True) -> list[Record]:
        """Those of ``issues`` that match a query, in its order."""
        query = Jql(self, jql)
        if query.matches is None and bounded:
            raise Fault("Unbounded JQL queries are not allowed here. Please add a search restriction to your query.")
        return ordered([issue for issue in issues if query.matches is None or query.matches(issue)], query.keys)

    def page_of_issues(self, jql: str, fields: str, limit: int, expand: str | None, token: str | None, by_name: bool, project_filter: str | None) -> str:
        wanted = self.requested(fields, expand)
        issues = self.newest(self.issues.values())
        if keys := [key.strip("'\"") for key in split(project_filter)]:
            allowed = {self.project_named(key, "project")["key"] for key in keys}
            issues = [issue for issue in issues if self.project_of(issue)["key"] in allowed]
        issues = self.found(jql, issues, bounded=not keys)
        # A token names the query it goes on with, so that another's is refused.
        mark, start = f"{zlib.crc32(repr((jql, keys)).encode())}", 0
        if token:
            try:
                given, _, place = base64.b64decode(token.encode("ascii"), validate=True).decode("ascii").partition(":")
                start = int(place) if given == mark and re.fullmatch("[1-9][0-9]{0,9}", place) else 0
            except (UnicodeError, binascii.Error):
                start = 0
            if not start:
                raise Fault("The provided next page token is invalid or expired.")
        result = {"total": -1, "start_at": 0, "max_results": limit, "issues": [self.shown(issue, wanted, expand=expand, by_name=by_name) for issue in issues[start:start + limit]]}
        if start + limit < len(issues):
            result["next_page_token"] = base64.b64encode(f"{mark}:{start + limit}".encode()).decode()
        return answer(result)

    @tool
    def jira_search(self, jql: str, fields: str, limit: int, start_at: int, projects_filter: str | None, expand: str | None, page_token: str | None, use_display_names: bool) -> str:
        try:
            return self.page_of_issues(jql, fields, limit, expand, page_token, use_display_names, projects_filter)
        except Fault as fault:
            raise Fault(f"Error searching issues: {fault}") from fault

    @tool
    def jira_get_sprint_issues(self, sprint_id: str, fields: str, start_at: int, limit: int) -> str:
        if not re.fullmatch("[0-9]{1,18}", sprint_id.strip()):
            raise Fault(f"Invalid sprint_id {sprint_id!r}: must be an integer")
        try:
            return self.page_of_issues(f"sprint = {int(sprint_id)}", fields, limit, None, None, False, None)
        except Fault as fault:
            raise Fault(f"Error searching issues for sprint: {fault}") from fault

    @tool
    def jira_get_board_issues(self, board_id: str, jql: str, fields: str, start_at: int, limit: int, expand: str) -> str:
        try:
            board = self.board(board_id)
            wanted = self.requested(fields, expand)
            issues = self.found(jql, [issue for issue in self.issues.values() if self.project_of(issue)["key"] == board["project"]], bounded=False)
        except Fault as fault:
            raise Fault(f"Error searching issues for board with JQL: {fault}") from fault
        return answer({"total": len(issues), "start_at": start_at, "max_results": limit, "issues": [self.shown(issue, wanted, expand=expand) for issue in issues[start_at:start_at + limit]]})

    def board(self, number: str) -> Record:
        if number not in self.boards:
            raise Fault("The requested board cannot be viewed because it either does not exist or you do not have permission to view it.")
        return self.boards[number]

    @tool
    def jira_search_fields(self, keyword: str, limit: int, refresh: bool) -> str:
        known = [(number, name, kind, list(clauses)) for number, name, kind, clauses in SYSTEM_FIELDS]
        known += [(field["id"], field["name"], field["type"], [f"cf[{field['id'].removeprefix('customfield_')}]", field["name"]]) for field in self.fields.values()]
        wanted = fold(keyword)

        def names(field: tuple[str, str, str, list[str]]) -> list[str]:
            return [fold(name) for name in (field[0], field[1], *field[3])]

        if wanted:
            known = sorted((field for field in known if any(wanted in name for name in names(field))), key=lambda field: wanted not in names(field))
        return answer([
            {"id": number, "key": number, "name": name, "custom": number.startswith("customfield_"), "orderable": True, "navigable": True, "searchable": bool(clauses), "clauseNames": clauses, "schema": self.schema(number, kind)}
            for number, name, kind, clauses in known[:limit]
        ])

    def transitions(self, issue: Record) -> list[Record]:
        return [transition for transition in self.project_of(issue)["transitions"] if issue["status"] in transition.get("from", [issue["status"]])]

    def transition_shown(self, transition: Record, expand: bool = False) -> Record:
        shown = {"id": transition["id"], "name": transition["name"], "to": self.status(transition["to"]), "to_status": transition["to"], "has_screen": "screen" in transition, "is_conditional": False}
        if expand and transition.get("required"):
            names = {number: (name, kind) for number, name, kind, _ in SYSTEM_FIELDS} | {field["id"]: (field["name"], field["type"]) for field in self.fields.values()}
            values = {"resolution": list(self.named["resolutions"]), "priority": list(self.named["priorities"])} | {field["id"]: field["options"] for field in self.fields.values() if "options" in field}
            shown["required_fields"] = [
                {"key": field, "name": names[field][0], "schema": self.schema(field, names[field][1]), **({"allowed_values": values[field]} if field in values else {})} for field in transition["required"]
            ]
        return shown

    @tool
    def jira_get_transitions(self, issue_key: str, expand_fields: bool) -> str:
        return answer([self.transition_shown(transition, expand_fields) for transition in self.transitions(self.issue(issue_key))])

    def move(self, issue: Record, transition: Record, fields: Record, comments: list[str], worklogs: list[tuple[int, str | None, str | None]]) -> None:
        """Takes the issue through a transition. Nothing is changed before all of it is known to be right."""
        changes = self.changes(fields, self.project_of(issue), issue["type"], screen=transition.get("screen") or ["none"])
        for field in transition.get("required", []):
            attribute = {"fixVersions": "fix_versions", "duedate": "due"}.get(field, field)
            held = changes.get("custom", {}).get(field, issue.get("custom", {}).get(field)) if field in self.fields else changes.get(attribute, None if field == "resolution" else issue.get(attribute))
            if held is None or held == []:
                raise Fault(f"{field}: {'Resolution' if field == 'resolution' else field} is required.")
        done = self.named["statuses"][transition["to"]]["category"] == "Done"
        resolution = changes.pop("resolution", transition.get("resolution", issue.get("resolution"))) if done else None
        for body in comments:
            self.comment(issue, body)
        for seconds, comment, started in worklogs:
            self.log(issue, seconds, comment, started)
        self.write(issue, changes)
        issue["status"] = transition["to"]
        if resolution is None:
            issue.pop("resolved", None)
        elif "resolved" not in issue or resolution != issue["resolution"]:
            issue["resolved"] = self.stamp
        put(issue, "resolution", resolution)

    def named_transition(self, issue: Record, wanted: str) -> Record:
        known = self.transitions(issue)
        for matches in (lambda transition: transition["id"] == wanted, lambda transition: transition["name"].casefold() == wanted.casefold()):
            if found := next(filter(matches, known), None):
                return found
        raise Fault(f"Transition '{wanted}' not found. Available options: {', '.join(f'{transition["name"]} ({transition["id"]})' for transition in known) or 'none'}")

    @tool
    def jira_transition_issue(self, issue_key: str, transition_id: str, fields: str | None, comment: str | None, update_data: str | None) -> str:
        if not transition_id:
            raise Fault("issue_key and transition_id are required.")
        given = {name: value for name, value in parsed_object(fields, "fields").items() if value is not None}
        updates = parsed_object(update_data, "update_data")
        issue = self.issue(issue_key)
        transition = self.named_transition(issue, transition_id)
        comments, worklogs = [comment] if comment else [], []
        for name, operations in updates.items():
            for operation in operations if isinstance(operations, list) else [operations]:
                added = operation.get("add") if isinstance(operation, dict) and set(operation) == {"add"} else None
                if not isinstance(added, dict) or name not in ("comment", "worklog") or set(added) - {"comment": {"body"}, "worklog": {"timeSpent", "timeSpentSeconds", "started", "comment"}}[name]:
                    raise unsupported(f"The operation {json.dumps({name: operation}, ensure_ascii=False)} in update_data")
                if any(not isinstance(value, str) for key, value in added.items() if key != "timeSpentSeconds"):
                    raise Fault(f"update_data: {json.dumps(added)} holds something that is not a text")
                if name == "comment":
                    comments.insert(len(comments) - bool(comment), added.get("body", ""))
                    continue
                seconds = added.get("timeSpentSeconds")
                if seconds is not None and type(seconds) is not int:
                    raise Fault("update_data: timeSpentSeconds is not a whole number")
                worklogs.append((duration(added.get("timeSpent"), "timeSpent") if seconds is None else seconds, added.get("comment"), added.get("started")))
        self.move(issue, transition, given, comments, worklogs)
        return answer({"message": f"Issue {issue_key} transitioned successfully", "issue": self.shown(issue, [*DEFAULT_FIELDS, "comment"], 10)})

    @tool
    def jira_get_worklog(self, issue_key: str) -> str:
        return answer({"worklogs": [self.worklog_shown(worklog) for worklog in self.issue(issue_key, "Error getting worklogs: Issue does not exist or you do not have permission to see it.").get("worklogs", [])]})

    @tool
    def jira_get_agile_boards(self, board_name: str | None, project_key: str | None, board_type: str | None, start_at: int, limit: int) -> str:
        if project_key and project_key not in self.projects or board_type and board_type not in ("scrum", "kanban", "simple"):
            raise failed([])
        found = [
            {"id": board["id"], "name": board["name"], "type": board["type"]} for board in self.boards.values()
            if fold(board_name or "") in fold(board["name"]) and project_key in (None, "", board["project"]) and board_type in (None, "", board["type"])
        ]
        return answer(found[start_at:start_at + limit])

    @tool
    def jira_get_sprints_from_board(self, board_id: str, state: str | None, start_at: int, limit: int) -> str:
        states = split(state) or ["future", "active", "closed"]
        if self.boards.get(board_id, {}).get("type") != "scrum" or set(states) - {"future", "active", "closed"}:
            raise failed([])
        found = [self.sprint_shown(sprint) for sprint in self.sprints.values() if sprint["board"] == board_id and sprint["state"] in states]
        return answer(found[start_at:start_at + limit])

    @tool
    def jira_get_link_types(self, name_filter: str | None) -> str:
        return answer([self.link_type(name) for name in self.named["link_types"] if (name_filter or "").lower() in name.lower()])

    @tool
    def jira_create_issue(self, project_key: str, summary: str, issue_type: str, assignee: str | None, description: str | None, components: str | None, additional_fields: str | None) -> str:
        given = parsed_object(additional_fields, "additional_fields")
        for name, value in (("project_key", project_key), ("summary", summary), ("issue_type", issue_type), ("description", description), ("assignee", assignee), ("components", split(components) or None)):
            if value is None:
                continue
            if name in given and given[name] != value:
                raise Fault(f"'{name}' is set both as a parameter and in additional_fields with different values. Set it in one place.")
            given[name] = value
        for name in ("project_key", "issue_type"):
            given.pop(name)
        if project_key not in self.projects:
            raise Fault("project: valid project is required")
        project = self.projects[project_key]
        types = [self.named["issue_types"][name] for name in project["issue_types"]]
        if issue_type.lower().replace("-", "").replace(" ", "") == "subtask":
            kind = next((kind for kind in types if kind["level"] < 0), None)
        else:
            kind = next((kind for kind in types if fold(kind["name"]) == fold(issue_type)), None)
        if not kind:
            raise Fault("issuetype: Specify a valid issue type")
        changes = {"priority": self.state["default_priority"]} | self.changes(given, project, kind["name"])
        self.check_parent(project, kind["name"], changes.get("parent"))
        if changes.get("sprint"):
            self.check_sprint(changes["sprint"], kind["level"])
        for field in self.fields.values():
            if field.get("required") and changes.get("custom", {}).get(field["id"]) is None:
                raise Fault(f"{field['id']}: {field['name']} is required.")
        number = 1 + max([project.get("last_number", 0), *(int(key.rpartition("-")[2]) for key in self.issues if key.rpartition("-")[0] == project_key)])
        issue = {"id": self.new_id(), "key": f"{project_key}-{number}", "type": kind["name"], "status": project["initial_status"], "reporter": self.state["me"], "creator": self.state["me"], "created": self.stamp}
        project["last_number"] = number
        self.write(issue, changes)
        self.state.setdefault("issues", []).append(issue)
        self.issues[issue["key"]] = issue
        return answer({"message": "Issue created successfully", "issue": self.shown(issue, None)})

    def update_fields(self, key: str, given: Record) -> None:
        """Sets fields of an issue, and takes it to a status given among them. It is all known to be right first."""
        issue = self.issue(key)
        status, transition = given.pop("status", None), None
        if status:
            known, wanted = self.transitions(issue), status.get("name") or status.get("id") if isinstance(status, dict) else status
            transition = next((known for known in known if str(wanted).lower() in (known["to"].lower(), known["id"])), None)
            if not transition:
                told = ", ".join(f"{transition['name']} -> {transition['to']}" for transition in known) or "None found"
                raise Fault(f"Could not find transition to status '{status}'. Available transitions: {told}")
        changes = self.changes(given, self.project_of(issue), issue["type"])
        if "parent" in changes:
            self.check_parent(self.project_of(issue), issue["type"], changes["parent"])
        if "sprint" in changes:
            self.check_sprint(changes["sprint"], self.level(issue))
        if transition:
            self.move(issue, transition, {}, [], [])
        if given:
            self.write(issue, changes)

    @tool
    def jira_update_issue(
        self, issue_key: str, fields: str | None, additional_fields: str | None, components: str | None, attachments: str | None, attachments_base64: str | None, transition: str | None,
        comment: str | None, comment_visibility: str | None, worklog: str | None, worklog_started: str | None, return_fields: str,
    ) -> str:
        given = parsed_object(fields, "fields") | parsed_object(additional_fields, "additional_fields")
        if components := split(components):
            given["components"] = components
        if attachments or attachments_base64 or {"attachments", "attachments_base64"} & set(given):
            raise unsupported("Attaching files")
        if comment and comment_visibility:
            raise unsupported("A comment's visibility")
        if transition:
            given.pop("status", None)
        if reserved := sorted({"issue_key", "return_fields"} & set(given)):
            raise Fault(f"fields/additional_fields cannot set {reserved}: reserved for this tool's own parameters, not Jira field names.")
        steps: list[tuple[str, str, Callable[[], Any]]] = []
        if given:
            steps.append(("fields_updated", f"Failed to update issue {issue_key}: ", lambda: self.update_fields(issue_key, given)))
        if transition:
            steps.append(("transition", "", lambda: self.move(self.issue(issue_key), self.named_transition(self.issue(issue_key), transition), {}, [], [])))
        if comment:
            steps.append(("comment", "Error adding comment: ", lambda: self.comment(self.issue(issue_key), comment)))
        if worklog:
            steps.append(("worklog", "Error adding worklog: ", lambda: self.log(self.issue(issue_key), clock(worklog), None, worklog_started)))
        performed, missed = [], []
        for name, told, act in steps:
            try:
                act()
                performed.append({"transition": f"transitioned_to:{transition}", "comment": "comment_added", "worklog": "worklog_added"}.get(name, name))
            except Fault as fault:
                missed.append(f"{name}: {told}{fault}")
        shown = {"key": issue_key}
        if issue_key in self.issues:
            shown = self.shown(self.issues[issue_key], self.requested(return_fields, None))
        else:
            missed.append(f"refetch: Issue {issue_key} not found. Verify the issue key and project access.")
        message = ("Issue update completed with errors" if performed else "Issue update failed") if missed else "Issue updated successfully" if performed else "No issue updates were requested"
        result = answer({"message": message, "issue": shown, "operations_performed": performed, "operations_failed": missed})
        if missed:
            raise ToolError(result, flagged=False, keeps=True)
        return result

    @tool
    def jira_assign_issue(self, issue_key: str, assignee: str | None) -> str:
        try:
            issue = self.issue(issue_key)
            put(issue, "assignee", self.assignable(parsed_object(assignee, "assignee") if assignee and assignee.strip().startswith("{") else assignee))
        except Fault as fault:
            raise Fault(f"Failed to assign issue {issue_key}: {fault}") from fault
        issue["updated"] = self.stamp
        return answer({"message": f"Issue {issue_key} assigned successfully", "issue": self.shown(issue, [*DEFAULT_FIELDS, "comment"], 10)})

    @tool
    def jira_delete_issue(self, issue_key: str) -> str:
        issue = self.issue(issue_key, "Error deleting issue {key}: Issue does not exist or you do not have permission to see it.")
        children = [child for child in self.issues.values() if child.get("parent") == issue_key]
        if any(self.level(child) < 0 for child in children):
            raise Fault(f"Error deleting issue {issue_key}: The issue '{issue_key}' has subtasks.  You must specify the 'deleteSubtasks' parameter to delete this issue and all its subtasks.")
        for child in children:
            del child["parent"]
        project = self.project_of(issue)
        project["last_number"] = max(project.get("last_number", 0), *(int(key.rpartition("-")[2]) for key in self.issues if key.rpartition("-")[0] == project["key"]))
        self.state["issues"].remove(issue)
        self.state["links"] = [link for link in self.state.get("links", []) if issue_key not in (link["inward"], link["outward"])]
        return answer({"message": f"Issue {issue_key} has been deleted successfully."})

    @tool
    def jira_add_comment(self, issue_key: str, body: str, visibility: str | None, public: bool | None) -> str:
        if visibility or public is not None:
            raise unsupported("A comment's visibility")
        comment = self.comment(self.issue(issue_key, "Error adding comment: Issue does not exist or you do not have permission to see it."), body)
        return answer({"id": comment["id"], "body": body, "created": self.spaced_time(comment["created"]), "author": self.users[comment["author"]]["name"]})

    @tool
    def jira_edit_comment(self, issue_key: str, comment_id: str, body: str, visibility: str | None) -> str:
        if visibility:
            raise unsupported("A comment's visibility")
        issue = self.issue(issue_key, "Error editing comment: Issue does not exist or you do not have permission to see it.")
        comment = next((comment for comment in issue.get("comments", []) if comment["id"] == comment_id), None)
        if not comment:
            raise Fault(f"Error editing comment: Can not find a comment for the id: {comment_id}.")
        if not body.strip() or len(body) > 32767:
            raise Fault("Error editing comment: Comment body can not be empty, or longer than 32,767 characters!")
        comment["body"], comment["updated"], issue["updated"] = body, self.stamp, self.stamp
        return answer({"id": comment_id, "body": body, "updated": self.spaced_time(comment["updated"]), "author": self.users[comment["author"]]["name"]})

    @tool
    def jira_add_worklog(self, issue_key: str, time_spent: str, comment: str | None, started: str | None, original_estimate: str | None, remaining_estimate: str | None) -> str:
        try:
            issue = self.issue(issue_key)
            original = duration(original_estimate, "originalEstimate") if original_estimate else None
            remaining = duration(remaining_estimate, "newEstimate") if remaining_estimate else None
            seconds = clock(time_spent)
            if original is not None:
                self.write(issue, {"original_estimate": original})
            worklog = self.log(issue, seconds, comment, started, remaining)
        except Fault as fault:
            raise Fault(f"Error adding worklog: {fault}") from fault
        return answer({"message": "Worklog added successfully", "worklog": self.worklog_shown(worklog) | {"original_estimate_updated": original is not None, "remaining_estimate_updated": remaining is not None}})

    @tool
    def jira_link_to_epic(self, issue_key: str, epic_key: str) -> str:
        try:
            issue, epic = self.issue(issue_key, "Issue {key} not found"), self.issue(epic_key, "Issue {key} not found")
            if self.level(epic) != 1:
                raise Fault(f"{epic_key} is not an Epic")
            self.check_parent(self.project_of(issue), issue["type"], epic_key)
        except Fault as fault:
            raise Fault(f"Error linking issue to epic: {fault}") from fault
        self.write(issue, {"parent": epic_key})
        return answer({"message": f"Issue {issue_key} has been linked to epic {epic_key}.", "issue": self.shown(issue, [*DEFAULT_FIELDS, "comment"], 10)})

    @tool
    def jira_create_issue_link(self, link_type: str, inward_issue_key: str, outward_issue_key: str, comment: str | None, comment_visibility: str | None) -> str:
        if comment_visibility:
            raise unsupported("A comment's visibility")
        kind = next((name for name in self.named["link_types"] if fold(name) == fold(link_type)), None)
        if not kind:
            raise Fault(f"No issue link type with name '{link_type}' found.")
        inward, outward = self.issue(inward_issue_key), self.issue(outward_issue_key)
        if inward is outward:
            raise Fault("You cannot link an issue to itself.")
        # Jira answers a link that is there already as it does a new one.
        if not any((link["type"], link["inward"], link["outward"]) == (kind, inward_issue_key, outward_issue_key) for link in self.state.get("links", [])):
            self.state.setdefault("links", []).append({"id": self.new_id(), "type": kind, "inward": inward_issue_key, "outward": outward_issue_key})
            inward["updated"] = outward["updated"] = self.stamp
        if comment:
            self.comment(inward, comment)
        return answer({"success": True, "message": f"Link created between {inward_issue_key} and {outward_issue_key}", "link_type": link_type, "inward_issue": inward_issue_key, "outward_issue": outward_issue_key})

    @tool
    def jira_create_remote_issue_link(self, issue_key: str, url: str, title: str, summary: str | None, relationship: str | None, icon_url: str | None) -> str:
        if not url or not title:
            raise Fault(f"{'title' if url else 'url'} is required.")
        for address in filter(None, (url, icon_url)):
            if not is_address(address):
                raise Fault(f"object: '{address}' is not a valid URL")
        issue = self.issue(issue_key)
        issue.setdefault("remote_links", []).append(link := {"id": self.new_id(), "url": url, "title": title})
        for key, value in (("summary", summary), ("relationship", relationship), ("icon", icon_url)):
            put(link, key, value)
        issue["updated"] = self.stamp
        return answer({"success": True, "message": f"Remote link created for issue {issue_key}", "issue_key": issue_key, "link_title": title, "link_url": url, "relationship": relationship or ""})

    @tool
    def jira_remove_issue_link(self, link_id: str) -> str:
        link = next((link for link in self.state.get("links", []) if link["id"] == link_id), None)
        if not link:
            raise Fault(f"No issue link with id '{link_id}' exists.")
        self.state["links"].remove(link)
        for key in (link["inward"], link["outward"]):
            self.issues[key]["updated"] = self.stamp
        return answer({"success": True, "message": f"Link with ID {link_id} has been removed", "link_id": link_id})

    @tool
    def jira_create_sprint(self, board_id: str, name: str, start_date: str, end_date: str, goal: str | None) -> str:
        start, end = self.instant(start_date, UTC), self.instant(end_date, UTC)
        for given, date_, called in ((start_date, start, "Start"), (end_date, end, "End")):
            if not given.strip():
                raise Fault(f"{called} date is required.")
            if not date_:
                raise Fault(f"Invalid date format: {given}")
        if start < self.now:
            raise Fault("Start date cannot be in the past.")
        if start >= end:
            raise Fault("Start date must be before end date.")
        if self.board(board_id)["type"] != "scrum":
            raise Fault("The board does not support sprints")
        if not is_sprint_name(name):
            raise Fault("The sprint name must be one line of 1 to 30 characters.")
        sprint = {"id": self.new_id(), "board": board_id, "name": name.strip(), "state": "future", "start": start.isoformat(), "end": end.isoformat()}
        put(sprint, "goal", goal)
        self.state.setdefault("sprints", []).append(sprint)
        return answer(self.sprint_shown(sprint))

    @tool
    def jira_update_sprint(self, sprint_id: str, name: str | None, state: str | None, start_date: str | None, end_date: str | None, goal: str | None) -> str:
        wrong = failed({"error": f"Failed to update sprint {sprint_id}. Check logs for details."})
        sprint = self.sprints.get(sprint_id)
        dates = {key: self.instant(given, UTC) for key, given in (("start", start_date), ("end", end_date)) if given}
        if not sprint or None in dates.values() or name and not is_sprint_name(name):
            raise wrong
        moved = (state or sprint["state"]) != sprint["state"]
        if sprint["state"] == "closed" and (moved or dates) or moved and (sprint["state"], state) not in (("future", "active"), ("active", "closed")):
            raise wrong
        changed = sprint | {key: value.isoformat() for key, value in dates.items()}
        if state == "active" and ({"start", "end"} - set(changed) or moved and any(other["board"] == sprint["board"] and other["state"] == "active" for other in self.sprints.values())):
            raise wrong
        if (state or sprint["state"]) == "active" and self.is_later(changed["start"]):
            raise wrong
        if {"start", "end"} <= set(changed) and when(changed["start"]) >= when(changed["end"]):
            raise wrong
        sprint |= changed | {key: value for key, value in (("name", name and name.strip()), ("state", state), ("goal", goal)) if value}
        if moved and state == "closed":
            sprint["completed"] = self.stamp
        return answer(self.sprint_shown(sprint))

    def moved(self, issue_keys: str, sprint: str | None) -> list[str]:
        """Takes issues into a sprint, or out of theirs."""
        keys = split(issue_keys)
        if not keys or len(keys) > 50:
            raise Fault("Between 1 and 50 issues can be moved in one operation.")
        for key in keys:
            self.check_sprint(sprint, self.level(self.issue(key, "Issue {key} does not exist or you do not have permission to see it.")))
        for key in keys:
            self.enter(self.issues[key], sprint)
        return keys

    @tool
    def jira_add_issues_to_sprint(self, sprint_id: str, issue_keys: str) -> str:
        if sprint_id not in self.sprints:
            raise Fault("Sprint does not exist.")
        keys = self.moved(issue_keys, sprint_id)
        return answer({"message": f"Successfully added {len(keys)} issue(s) to sprint", "sprint_id": sprint_id, "issue_keys": keys})

    @tool
    def jira_move_issues_to_backlog(self, issue_keys: str) -> str:
        keys = self.moved(issue_keys, None)
        return answer({"message": f"Successfully moved {len(keys)} issue(s) to backlog", "issue_keys": keys})

    def listed_project(self, key: str) -> Record:
        """The project whose parts are asked for: the connector answers with no parts when there is none."""
        if key not in self.projects:
            raise failed([])
        return self.projects[key]

    @tool
    def jira_get_project_issue_types(self, project_key: str) -> str:
        kinds = [self.named["issue_types"][name] for name in self.listed_project(project_key)["issue_types"]]
        return answer([{"id": kind["id"], "name": kind["name"], "description": kind.get("description", ""), "subtask": kind["level"] < 0} for kind in kinds])

    @tool
    def jira_get_create_fields(self, project_key: str, issue_type_id: str) -> str:
        kind = next((kind for name in self.listed_project(project_key)["issue_types"] if (kind := self.named["issue_types"][name])["id"] == issue_type_id), None)
        if not kind:
            raise failed([])
        settable = [field for field in SYSTEM_FIELDS if field[0] not in ("status", "resolution", "created", "updated", "resolutiondate", "comment", "worklog", "issuelinks", "subtasks")]
        found = [(number, name, number in ("summary", "issuetype", "reporter", "project") or number == "parent" and kind["level"] < 0, self.schema(number, type_)) for number, name, type_, _ in settable]
        found += [(field["id"], field["name"], field.get("required", False), self.schema(field["id"], field["type"])) for field in self.fields.values()]
        return answer([{"field_id": number, "name": name, "required": required, "schema": schema} for number, name, required, schema in found])

    @tool
    def jira_get_project_versions(self, project_key: str) -> str:
        found = []
        for version in self.listed_project(project_key).get("versions", []):
            told = {"id": version["id"], "name": version["name"], "released": version["released"], "archived": version.get("archived", False)}
            found.append(told | {name: version[key] for key, name in (("description", "description"), ("start_date", "startDate"), ("release_date", "releaseDate")) if key in version})
        return answer(found)

    @tool
    def jira_get_project_components(self, project_key: str) -> str:
        found = []
        for part in self.listed_project(project_key).get("components", []):
            lead = {"lead": {"accountId": part["lead"], "displayName": self.users[part["lead"]]["name"]}} if "lead" in part else {}
            found.append({"self": f"{self.state['site']}/rest/api/2/component/{part['id']}", "id": part["id"], "name": part["name"], **({"description": part["description"]} if "description" in part else {}), **lead, "project": project_key})
        return answer(found)

    @tool
    def jira_get_all_projects(self, include_archived: bool) -> str:
        return answer([self.project_shown(project) for project in self.projects.values()])

    # Confluence.

    def page(self, number: str) -> Record:
        if number not in self.pages:
            raise Fault("404 Client Error: Not Found: there is no content with this id, or you do not have permission to view it")
        return self.pages[number]

    def space(self, key: str) -> Record:
        if key not in self.spaces:
            raise Fault(f"Space with key '{key}' not found")
        return self.spaces[key]

    def read(self, body: str, page: str | None = None) -> str:
        return markdown(body, {person: user["name"] for person, user in self.users.items()}, f"{self.state['site']}/wiki/download/attachments/{page}" if page else None)

    def page_shown(self, page: Record, version: Record | None = None, content: tuple[str, str] | None = None, names: bool = False) -> Record:
        """A page as it is, or as a version was; ``content`` its text and that text's format. People are account ids, or
        ``names``, as in the answers of the search."""
        version = version or page["versions"][-1]
        called = (lambda person: self.users[person]["name"]) if names else (lambda person: person)
        shown = {
            "id": page["id"], "title": version["title"], "type": "page", "created": self.shown_time(page["created"]), "updated": self.shown_time(version["created"]),
            "url": f"{self.state['site']}/wiki/spaces/{page['space']}/pages/{page['id']}", "subtype": page.get("subtype"), "space": {"key": page["space"], "name": self.spaces[page["space"]]["name"]},
            "author": called(page["author"]), "version": version["number"], "version_author": called(version["author"]), "version_date": zulu(version["created"]), "attachments": [],
            "content": {"value": content[0], "format": content[1]} if content and content[0] else None, "emoji": page.get("emoji"), "page_width": page.get("width"),
        }
        return {key: value for key, value in shown.items() if value is not None}

    def comment_page(self, comment: Record, page: Record) -> Record:
        """A comment on a page, as the connector gives it."""
        inline = self.thread(comment, page).get("selection")
        shown = {
            "id": comment["id"], "body": self.read(comment["body"]), "created": self.shown_time(comment["created"]), "updated": self.shown_time(comment["created"]), "title": f"Re: {page['title']}",
            "parent_comment_id": comment.get("parent"), "location": "inline" if inline else "footer", "original_selection": comment.get("selection"),
            "resolution_status": ("resolved" if comment.get("resolved") else "open") if "selection" in comment else None,
        }
        return {key: value for key, value in shown.items() if value is not None}

    def thread(self, comment: Record, page: Record) -> Record:
        """The comment that began the thread a comment is in."""
        known = {other["id"]: other for other in page["comments"]}
        while "parent" in comment:
            comment = known[comment["parent"]]
        return comment

    def comments_of(self, page: Record, inline: bool) -> list[Record]:
        """The page's comments of one kind: those that began threads, then the answers to them, and so on."""
        known = page.get("comments", [])
        row = [comment for comment in known if "parent" not in comment and ("selection" in comment) == inline]
        found = []
        while row:
            found += row
            row = [answer for comment in row for answer in known if answer.get("parent") == comment["id"]]
        return [self.comment_page(comment, page) for comment in found]

    def contents(self, spaces: bool) -> list[Record]:
        """What a query of CQL looks through, each as what its fields hold; ``thing`` is what it is of."""
        found = []
        for page in self.pages.values():
            last, title = page["versions"][-1], page["title"]
            shared = {"space": [page["space"]], "lastmodified": when(last["created"]), "created": when(page["created"])}
            people = {"creator": [page["author"]], "contributor": sorted({version["author"] for version in page["versions"]} | {page["author"]})}
            found.append(shared | people | {
                "type": ["page"], "id": [page["id"]], "title": [title], "label": page.get("labels", []), "text": [f"{title}\n{plain(last['body'])}"],
                "parent": [page["parent"]] if "parent" in page else [], "ancestor": self.above(page)[1:], "thing": page,
            })
            for comment in page.get("comments", []):
                made = when(comment["created"])
                found.append(shared | {
                    "type": ["comment"], "id": [comment["id"]], "title": [f"Re: {title}"], "text": [plain(comment["body"])], "creator": [comment["author"]], "contributor": [comment["author"]],
                    "created": made, "lastmodified": made, "thing": (comment, page),
                })
        for item in found:
            item["space.title"] = [self.spaces[item["space"][0]]["name"]]
            for key in ("creator", "contributor"):
                item[f"{key}.fullname"] = [self.users[person]["name"] for person in item[key]]
        if spaces:
            found += [{"type": ["space"], "id": [space["id"]], "space": [space["key"]], "space.title": [space["name"]], "title": [space["name"]], "text": [space["name"]], "thing": space} for space in self.spaces.values()]
        return found

    def content_shown(self, item: Record) -> Record:
        """One result of the search, its text cut to an excerpt."""
        thing = item["thing"]
        if item["type"] == ["space"]:
            return {"id": thing["id"], "title": thing["name"], "type": "space", "created": "", "updated": "", "url": f"{self.state['site']}/wiki/spaces/{thing['key']}", "space": {"key": thing["key"], "name": thing["name"]}, "attachments": []}
        if item["type"] == ["page"]:
            return self.page_shown(thing, content=(excerpt(thing["versions"][-1]["body"]), "view"), names=True)
        comment, page = thing
        name, told = self.users[comment["author"]]["name"], self.shown_time(comment["created"])
        return {
            "id": comment["id"], "title": item["title"][0], "type": "comment", "created": told, "updated": told, "url": f"{self.state['site']}/wiki/spaces/{page['space']}/pages/{comment['id']}",
            "space": {"key": page["space"], "name": self.spaces[page["space"]]["name"]}, "author": name, "version": 1, "version_author": name, "version_date": zulu(comment["created"]), "attachments": [],
            "content": {"value": excerpt(comment["body"]), "format": "view"},
        }

    @tool
    def confluence_search(self, query: str, limit: int, spaces_filter: str | None) -> str:
        if not any(sign in query for sign in ("=", "~", ">", "<", " AND ", " OR ", "currentUser()")):
            query = f'siteSearch ~ "{query}"'
        search = Cql(self, query)
        allowed = {key.strip("'\"").casefold() for key in split(spaces_filter)}
        items = [item for item in self.contents("space" in search.types) if search.matches(item) and (not allowed or item["space"][0].casefold() in allowed)]
        if search.keys:
            items = ordered(items, search.keys)
        else:
            items = ordered(items, [(lambda item: any(match(item["title"][0]) for match in search.texts), True), (lambda item: item.get("lastmodified"), True)])
        return answer([self.content_shown(item) for item in items[:limit]])

    @tool
    def confluence_get_page(self, page_id: str | None, title: str | None, space_key: str | None, include_metadata: bool, convert_to_markdown: bool) -> str:
        if page_id:
            page = self.pages.get(page_number(page_id))
            if not page:
                raise failed({"error": f"Failed to retrieve page by ID '{page_id}': Error retrieving page content: Failed to get page '{page_number(page_id)}': 404 Client Error: Not Found"})
        elif title and space_key:
            page = next((page for page in self.pages.values() if page["title"] == title and page["space"] == space_key), None)
            if not page:
                raise failed({"error": f"Page with title '{title}' not found in space '{space_key}'."})
        else:
            raise Fault("Either 'page_id' OR both 'title' and 'space_key' must be provided.")
        body = page["versions"][-1]["body"]
        content = (self.read(body, page["id"]), "markdown") if convert_to_markdown else (body, "storage")
        return answer({"metadata": self.page_shown(page, content=content)} if include_metadata else {"content": {"value": content[0]}})

    @tool
    def confluence_get_page_children(self, parent_id: str, expand: str, limit: int, include_content: bool, convert_to_markdown: bool, start: int, include_folders: bool) -> str:
        if parent_id not in self.pages:
            raise failed({"error": f"Failed to get child pages: Failed to get direct children for page '{parent_id}': 404 Client Error: Not Found"})
        children = [page for page in self.pages.values() if page.get("parent") == parent_id][start:start + limit]
        shown = []
        for page in children:
            if include_content or "body" in expand:
                body = page["versions"][-1]["body"]
                found = self.page_shown(page, content=(self.read(body, page["id"]), "markdown") if convert_to_markdown else (body, "storage"))
                shown.append({key: value for key, value in found.items() if key not in ("emoji", "page_width")})
            else:
                # The API lists children without who made and changed them, or when.
                shown.append({"id": page["id"], "title": page["title"], "type": "page", "created": "", "updated": "", "url": f"{self.state['site']}/wiki/spaces/{page['space']}/pages/{page['id']}", "space": {"key": page["space"], "name": self.spaces[page["space"]]["name"]}, "attachments": []})
        return answer({"parent_id": parent_id, "count": len(shown), "limit_requested": limit, "start_requested": start, "results": shown})

    @tool
    def confluence_get_space_page_tree(self, space_key: str, limit: int) -> str:
        if space_key not in self.spaces:
            raise Fault(f"Failed to fetch page tree: Failed to list pages for space '{space_key}': Space with key '{space_key}' not found")
        pages = [page for page in self.pages.values() if page["space"] == space_key]
        listed = {page["id"] for page in pages[:limit]}
        places = Counter()
        rows = []
        for page in pages:
            above = self.above(page)[1:]
            place, places[page.get("parent")] = places[page.get("parent")], places[page.get("parent")] + 1
            if page["id"] in listed:
                # As the connector counts them: the pages above it that are listed too.
                depth = next((number for number, parent in enumerate(above) if parent not in listed), len(above))
                rows.append({"id": page["id"], "title": page["title"], "parent_id": page.get("parent"), "position": place, "depth": depth})
        rows.sort(key=lambda row: (row["depth"], row["position"], row["title"]))
        found = {"space_key": space_key, "total_pages": len(rows), "has_more": len(pages) > limit, "pages": rows}
        if len(pages) > limit:
            found |= {"next_start": 0, "hint": f"Results truncated at {limit} pages. Increase limit to see more."}
        return answer(found)

    @tool
    def confluence_get_comments(self, page_id: str) -> str:
        if page_id not in self.pages:
            raise failed([])
        page = self.pages[page_id]
        return answer(self.comments_of(page, inline=False) + self.comments_of(page, inline=True))

    @tool
    def confluence_get_inline_comments(self, page_id: str) -> str:
        found = self.comments_of(self.pages.get(page_id, {}), inline=True)
        result = {"success": True, "page_id": page_id, "count": len(found), "comments": found}
        if page_id not in self.pages:
            raise failed(result)
        return answer(result)

    def body(self, text: str | None, form: str, layout: str | None = None, forms: tuple[str, ...] = ("markdown", "storage")) -> str:
        """A body as given, in storage format. It is known to be well-formed."""
        if form not in forms:
            raise Fault(f"Invalid content_format '{form}'. Must be 'markdown' or 'storage'.")
        body = from_markdown(text, layout) if form == "markdown" else text
        storage(body)
        return body

    def answered(self, page: Record, comment: Record, message: str) -> str:
        page.setdefault("comments", []).append(comment)
        return answer({"success": True, "message": message, "comment": self.comment_page(comment, page)})

    @tool
    def confluence_add_comment(self, page_id: str, body: str, content_format: str) -> str:
        try:
            text = self.body(body, content_format)
        except Fault as fault:
            raise failed({"success": False, "message": f"Error adding comment to page {page_id}", "error": str(fault)}) from fault
        if page_id not in self.pages or not text.strip():
            raise failed({"success": False, "message": f"Unable to add comment to page {page_id}. API request completed but comment creation unsuccessful."})
        return self.answered(self.pages[page_id], {"id": self.new_id(), "author": self.state["me"], "body": text, "created": self.stamp}, "Comment added successfully")

    @tool
    def confluence_reply_to_comment(self, comment_id: str, body: str, content_format: str) -> str:
        try:
            text = self.body(body, content_format)
        except Fault as fault:
            raise failed({"success": False, "message": f"Error replying to comment {comment_id}", "error": str(fault)}) from fault
        if comment_id not in self.comments or not text.strip():
            raise failed({"success": False, "message": f"Unable to reply to comment {comment_id}. API request completed but reply creation unsuccessful."})
        return self.answered(self.comments[comment_id][0], {"id": self.new_id(), "author": self.state["me"], "body": text, "created": self.stamp, "parent": comment_id}, "Reply added successfully")

    @tool
    def confluence_add_inline_comment(self, page_id: str, body: str, text_selection: str, text_selection_match_count: int, text_selection_match_index: int, content_format: str) -> str:
        try:
            text = self.body(body, content_format)
        except Fault as fault:
            raise failed({"success": False, "message": f"Error adding inline comment to page {page_id}", "error": str(fault)}) from fault
        times = plain(self.pages[page_id]["versions"][-1]["body"]).count(text_selection) if page_id in self.pages and text_selection.strip() else 0
        if not text.strip() or not times or times != text_selection_match_count or text_selection_match_index >= times:
            raise failed({"success": False, "message": f"Unable to add inline comment to page {page_id}. API request completed but comment creation unsuccessful."})
        return self.answered(self.pages[page_id], {"id": self.new_id(), "author": self.state["me"], "body": text, "created": self.stamp, "selection": text_selection}, "Inline comment added successfully")

    @tool
    def confluence_get_labels(self, page_id: str) -> str:
        try:
            return self.labels_shown(self.page(page_id))
        except Fault as fault:
            raise Fault(f"Failed fetching labels from page {page_id}: {fault}") from fault

    def labels_shown(self, page: Record) -> str:
        return answer([{"id": str(zlib.crc32(label.encode())), "name": label, "prefix": "global", "label": label} for label in page.get("labels", [])])

    @tool
    def confluence_add_label(self, page_id: str, name: str) -> str:
        label = name.strip().lower()
        try:
            page = self.page(page_id)
            if not is_label(label):
                raise Fault("a label is 1 to 255 characters without spaces or any of ( ! # & ( ) * , . : ; < > ? @ [ ] ^")
        except Fault as fault:
            raise Fault(f"Failed to add label '{name}' to page {page_id}: {fault}") from fault
        if label not in page.setdefault("labels", []):
            page["labels"].append(label)
        return self.labels_shown(page)

    def page_given(self, title: str, content: str | None, content_file: str | None, form: str, anchors: bool, layout: str | None, width: str | None) -> tuple[str, str]:
        """The title and the body of a page as given, and known to be right."""
        if form not in ("markdown", "wiki", "storage", "xhtml"):
            raise Fault(f"Invalid content_format: {form}. Must be 'markdown', 'wiki', 'storage', or 'xhtml'")
        if content is not None and content_file:
            raise Fault("Provide either 'content' or 'content_file', not both.")
        if content_file:
            raise unsupported("Reading a page's body from a content_file")
        if content is None:
            raise Fault("One of 'content' or 'content_file' must be provided.")
        if form == "wiki":
            raise unsupported("Wiki markup")
        if anchors and form == "markdown":
            raise unsupported("Making heading anchors")
        if layout and layout not in TABLE_WIDTHS:
            raise Fault(f"Invalid table_layout: {layout}. Options: 'full-width', 'wide', 'default'")
        if width and width not in ("full-width", "max", "default"):
            raise Fault(f"Invalid page_width: {width}. Options: 'full-width', 'default'")
        return title.strip(), self.body(content, "storage" if form == "xhtml" else form, layout)

    def check_title(self, title: str, space: str, page: Record | None = None) -> None:
        if not title or len(title) > 255:
            raise Fault("a title of 1 to 255 characters is required")
        if any(other is not page and other["space"] == space and fold(other["title"]) == fold(title) for other in self.pages.values()):
            raise Fault(f"A page with this title already exists: A page already exists with the same TITLE in this space: {title}")

    @tool
    def confluence_create_page(
        self, space_key: str, title: str, content: str | None, parent_id: str | None, content_format: str, enable_heading_anchors: bool, include_content: bool, emoji: str | None,
        content_file: str | None, page_width: str | None, table_layout: str | None, subtype: str | None,
    ) -> str:
        given = self.page_given(title, content, content_file, content_format, enable_heading_anchors, table_layout, page_width)
        try:
            space = self.space(space_key)
            self.check_title(given[0], space_key)
            if subtype and subtype != "live":
                raise Fault(f"Invalid subtype: {subtype}. It can only be 'live'")
            if parent_id and self.page(parent_id)["space"] != space_key:
                raise Fault("The parent page is in another space")
        except Fault as fault:
            raise Fault(f"Failed to create page '{title}' in space {space_key}: {fault}") from fault
        page = {"id": self.new_id(), "space": space_key, "title": given[0], "author": self.state["me"], "created": self.stamp}
        page["versions"] = [{"number": 1, "title": given[0], "body": given[1], "author": self.state["me"], "created": self.stamp}]
        for key, value in (("parent", parent_id or space.get("homepage")), ("emoji", emoji), ("width", page_width), ("subtype", subtype)):
            put(page, key, value)
        self.state.setdefault("pages", []).append(page)
        return answer({"message": "Page created successfully", "page": self.page_shown(page, content=(self.read(given[1], page["id"]), "markdown") if include_content else None)})

    @tool
    def confluence_update_page(
        self, page_id: str, title: str, content: str | None, is_minor_edit: bool, version_comment: str | None, parent_id: str | None, content_format: str, enable_heading_anchors: bool,
        include_content: bool, emoji: str | None, content_file: str | None, page_width: str | None, table_layout: str | None,
    ) -> str:
        given = self.page_given(title, content, content_file, content_format, enable_heading_anchors, table_layout, page_width)
        try:
            page = self.page(page_id)
            self.check_title(given[0], page["space"], page)
            if parent_id:
                self.check_under(page, self.page(parent_id))
                if self.pages[parent_id]["space"] != page["space"]:
                    raise Fault("The parent page is in another space")
        except Fault as fault:
            raise Fault(f"Failed to update page {page_id}: {fault}") from fault
        page["versions"].append(version := {"number": page["versions"][-1]["number"] + 1, "title": given[0], "body": given[1], "author": self.state["me"], "created": self.stamp})
        page["title"] = given[0]
        put(version, "message", version_comment)
        if parent_id and page.get("parent") != parent_id:
            page["parent"] = parent_id
            self.state["pages"].remove(page)
            self.state["pages"].append(page)
        for key, value in (("emoji", emoji), ("width", page_width)):
            if value is not None:
                put(page, key, value)
        return answer({"message": "Page updated successfully", "page": self.page_shown(page, content=(self.read(given[1], page_id), "markdown") if include_content else None)})

    def check_under(self, page: Record, parent: Record) -> None:
        if page["id"] in self.above(parent):
            raise Fault("A page cannot be moved under itself or one of the pages under it")

    @tool
    def confluence_delete_page(self, page_id: str) -> str:
        if page_id not in self.pages:
            raise failed({"success": False, "message": f"Error deleting page {page_id}", "error": f"Failed to delete page {page_id}: Failed to delete page '{page_id}': 404 Client Error: Not Found"})
        page = self.pages[page_id]
        for child in self.pages.values():
            if child.get("parent") == page_id:
                put(child, "parent", page.get("parent"))
        self.state["pages"].remove(page)
        if self.spaces[page["space"]].get("homepage") == page_id:
            del self.spaces[page["space"]]["homepage"]
        return answer({"success": True, "message": f"Page {page_id} deleted successfully"})

    @tool
    def confluence_move_page(self, page_id: str, target_parent_id: str | None, target_space_key: str | None, position: str) -> str:
        if not target_parent_id and not target_space_key:
            raise Fault("At least one of target_parent_id or target_space_key must be provided.")
        try:
            page = self.page(page_id)
            if not target_parent_id:
                raise Fault("404 Client Error: Not Found: on Cloud a page is moved to a target page: give target_parent_id")
            target = self.page(target_parent_id)
            if target_space_key and target["space"] != target_space_key:
                raise Fault(f"The target page is not in the space {target_space_key}")
            self.check_under(page, target)
            beneath = [other for other in self.pages.values() if page_id in self.above(other)]
            if page["space"] != target["space"]:
                if self.spaces[page["space"]].get("homepage") == page_id:
                    raise Fault("The homepage of a space cannot be moved out of it")
                for other in beneath:
                    self.check_title(other["title"], target["space"])
        except Fault as fault:
            raise Fault(f"Failed to move page '{page_id}': {fault}") from fault
        for other in beneath:
            other["space"] = target["space"]
        put(page, "parent", target_parent_id if position == "append" else target.get("parent"))
        pages = self.state["pages"]
        pages.remove(page)
        pages.insert(len(pages) if position == "append" else pages.index(target) + (position in ("below", "after")), page)
        return answer({"message": "Page moved successfully", "page": self.page_shown(page, content=(self.read(page["versions"][-1]["body"], page_id), "markdown"))})

    @tool
    def confluence_search_user(self, query: str, limit: int, group_name: str) -> str:
        if not any(sign in query for sign in ("=", "~", ">", "<", " AND ", " OR ", "user.")):
            query = f'user.fullname ~ "{query}"'
        try:
            search = Cql(self, query)
        except Fault as fault:
            raise failed({"error": f"An unexpected error occurred while searching for users: {fault}"}) from fault
        people = [user for user in self.users.values() if search.matches({"type": ["user"], "user": [user["id"]], "user.fullname": [user["name"]]})]
        return answer([
            {"entity_type": "user", "title": user["name"], "score": 0.0, "user": {"account_id": user["id"], "display_name": user["name"], "email": user["email"], "profile_picture": None, "is_active": user.get("active", True)}, "url": f"/people/{user['id']}"}
            for user in people[:limit]
        ])

    @tool
    def confluence_get_page_history(self, page_id: str, version: int, convert_to_markdown: bool) -> str:
        found = next((old for old in self.pages.get(page_id, {"versions": []})["versions"] if old["number"] == version), None)
        if not found:
            told = f"Version {version} not found for page '{page_id}'" if page_id in self.pages else f"Failed to get page '{page_id}' version {version}: 404 Client Error: Not Found"
            raise failed({"error": f"Failed to get page history: Error getting page history: {told}", "page_id": page_id, "version": version})
        content = (self.read(found["body"], page_id), "markdown") if convert_to_markdown else (found["body"], "storage")
        return answer({key: value for key, value in self.page_shown(self.pages[page_id], found, content).items() if key != "page_width"})


def has_controls(value: Any) -> bool:
    """Whether a text in the JSON ``value`` holds a control character that is no tab or end of a line."""
    return bool(re.search(r"(?<!\\)(?:\\\\)*\\(?:u00[01]|[bf])", json.dumps(value)))


def is_day(text: str) -> bool:
    try:
        return bool(re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", text) and date.fromisoformat(text))
    except ValueError:
        return False


def is_sprint_name(text: str) -> bool:
    return 0 < len(text.strip()) <= 30 and not re.search(r"[\n\r]", text.strip())


def is_address(text: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9+.-]*:\S+", text))


def is_label(text: str) -> bool:
    return bool(re.fullmatch(r"[^\s!#&()*,.:;<>?@\[\]^]{1,255}", text)) and text == text.lower()


def zulu(text: str | None) -> str | None:
    return when(text).strftime("%Y-%m-%dT%H:%M:%S.000Z") if text else None


def clock(text: str) -> int:
    """The seconds of a worklog as the connector counts them, by the clock and not by working days."""
    if found := re.fullmatch(r"\s*([0-9]{1,9})(?:\.[0-9]+)?s?\s*", text):
        return int(found[1])
    if not re.fullmatch(r"(\s*[0-9]{1,6}[wdhm])+\s*", text):
        raise Fault(f"'{text}' is not a time spent, such as 1h 30m")
    return sum(int(number) * {"w": 604800, "d": 86400, "h": 3600, "m": 60}[unit] for number, unit in re.findall("([0-9]+)([wdhm])", text))


def page_number(reference: str) -> str:
    """The id of a page given by its id or its address."""
    try:
        address = urlsplit(reference)
    except ValueError:
        return reference
    if found := re.search("/pages/([0-9]+)", address.path):
        return found[1]
    if len(given := parse_qs(address.query).get("pageId", [])) == 1:
        return given[0]
    return reference


def excerpt(body: str) -> str:
    return re.sub(r"\s+", " ", plain(body))[:300]
