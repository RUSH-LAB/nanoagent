"""Google Cloud: BigQuery, Cloud Storage, Cloud Logging and Compute Engine, through the tools of Google's own remote MCP servers.

The tools (connector.json, 20 of 54, and one more) are copied from what these servers answer to tools/list, read without an account on
2026-12-25: bigquery.googleapis.com/mcp, storage.googleapis.com/storage/mcp, logging.googleapis.com/mcp and
compute.googleapis.com/mcp. Google's reference pages publish the same text under CC BY 4.0 (docs.cloud.google.com/bigquery/docs/reference/mcp
and those of the other three). Changed here: the four servers are one, with their instructions joined, and no tool declares its output
schema or the scopes a sign-in needs; and the descriptions of execute_sql and execute_sql_readonly no longer send the agent after what is not
here: CREATE, DROP, models, the AI and ML functions, which are refused by name, and cancel_job. None of Google's tools writes a log entry, so
``logging_write_log`` is that of github.com/lockon-n/google-cloud-mcp at 7df9ca22 (MIT, see LICENSE). Left out are, among others: Storage's
read_text (read_object reads the same), its two metadata tools (the lists give all of it) and delete_bucket; Logging's buckets and views;
BigQuery's get_job and cancel_job (every query is done at once); creating, resizing and deleting virtual machines.

BigQuery's SQL is benchmark/sql.py's: SELECT, INSERT, UPDATE and DELETE. The rules, read on 2026-12-25 at docs.cloud.google.com:

  * bigquery/docs: a query is in one location; datasets and tables are named in their exact case, columns in any (lexical); INFORMATION_SCHEMA
    has TABLES and COLUMNS, of a dataset or, as `region-us`.INFORMATION_SCHEMA, of all datasets of a location (information-schema-tables,
    -columns); schemas: the names and types of columns; the result of a query cannot have two columns of one name;
  * storage/docs: buckets (names), objects (names), locations; a list is by name and, unless recursive, gives what lies deeper as prefixes;
  * logging/docs/view/logging-query-language: NOT binds first, then OR, then AND; texts are compared without case; a missing field of a
    payload or label matches nothing, != too, and any other missing field has its default, "" or 0; of a list, one item that matches is enough;
    names of fields keep their case in jsonPayload and labels, not in protoPayload;
  * compute/docs/instances: a stopped machine is TERMINATED.

Where Google documents nothing, the choice made here is this:

  * execute_sql answers in the form of the REST API's jobs.query, a TIMESTAMP as 2025-08-19 11:30:00+00, not as seconds. It gives no bytes
    processed or billed, not for a dryRun either, and a jobId only when there are more rows or some were changed. Labels and time limits
    are taken, and change nothing;
  * dataset and table ids are listed alone, without their project; a tampered pageToken is refused;
  * write_text without a contentType makes text/plain. A new object's generation is the time in microseconds, and one more for each;
  * reading part of an object that would cut a letter in two is refused;
  * in a log filter, =~, !~, SEARCH, sample and the other functions but log_id are refused by name, and so is : on a timestamp;
  * logging_write_log's entries have the resource type global, the time now, and are read at once;
  * a machine starts and stops at once, so its operation is DONE; starting one that is not TERMINATED, or stopping one that is not RUNNING, is
    refused. An unknown zone has no machines;
  * another project is refused as not accessible; the errors' words are, but for some of BigQuery's and Storage's, our own.

The data file: ``user``, the account's email; ``project``, its id; and maybe the lists below. Times are UTC, as 2025-08-19T11:30:00Z, and
none is after now.

  * ``datasets``: ``datasetId``, ``location`` (US, EU or as us-central1), ``tables``, maybe ``description``. A table has ``tableId``, ``schema``, a list
    of columns {name, type, maybe mode (NULLABLE, REQUIRED) and description}, and ``rows``; maybe ``description``, ``created``, ``modified``.
    A type is STRING, INTEGER, FLOAT, NUMERIC, BOOLEAN, DATE, DATETIME or TIMESTAMP. ``rows`` is a list of objects by column, a missing one NULL, or
    CSV text with a header, so maybe {"file": "001/orders.csv"}, where an empty cell is NULL and an empty line is refused. NUMERIC may be a number or a text. A table
    that a statement changed has a list of objects, every column in each, NUMERIC, dates and times as BigQuery casts them to text.
  * ``buckets``: ``bucketName``, ``location``, ``timeCreated``, ``objects``, maybe ``uniformBucketLevelAccess``. An object has ``objectName``,
    ``contentType``, ``text``, ``timeCreated``, and one written here ``generation``.
  * ``logs``: entries as Logging's LogEntry: ``logName`` (projects/<project>/logs/<id, URL-encoded>), ``timestamp``, ``severity``, ``insertId``,
    one of ``textPayload``, ``jsonPayload`` and ``protoPayload``, ``resource`` {type, labels}, and maybe ``labels``, ``httpRequest`` and ``trace``.
  * ``instances``: ``name``, ``zone``, ``id``, ``machineType``, ``status``, ``createTime``.
"""

import base64
import csv
import io
import json
import re
import unicodedata
from collections.abc import Callable
from datetime import UTC, datetime
from operator import eq, ge, gt, le, lt, ne
from typing import Any
from urllib.parse import quote, unquote

import sql
from apps import App, ToolError, problem

PAGE, MOST_ROWS, MOST_BYTES = 5000, 3000, 8 * 2**20
SEVERITIES = {"DEFAULT": 0, "DEBUG": 100, "INFO": 200, "NOTICE": 300, "WARNING": 400, "ERROR": 500, "CRITICAL": 600, "ALERT": 700, "EMERGENCY": 800}
# The types of columns as BigQuery's API names them, and as sql.py does.
COLUMN_TYPES = {"STRING": "STR", "INTEGER": "INT", "FLOAT": "FLOAT", "NUMERIC": ("DEC", 38, 9), "BOOLEAN": "BOOL", **{name: name for name in sql.DATES}}
# docs.cloud.google.com/storage/docs/locations: each location of a bucket, and its type.
LOCATIONS = dict.fromkeys(("US", "EU", "ASIA"), "multi-region") | dict.fromkeys(("ASIA1", "EUR4", "EUR5", "EUR7", "EUR8", "NAM4"), "dual-region") | {
    f"{area}{number}": "region" for area, numbers in {
        "AFRICA-SOUTH": "1", "ASIA-EAST": "1 2", "ASIA-NORTHEAST": "1 2 3", "ASIA-SOUTH": "1 2", "ASIA-SOUTHEAST": "1 2 3", "AUSTRALIA-SOUTHEAST": "1 2",
        "EUROPE-CENTRAL": "2", "EUROPE-NORTH": "1 2", "EUROPE-SOUTHWEST": "1", "EUROPE-WEST": "1 2 3 4 6 8 9 10 12", "ME-CENTRAL": "1 2", "ME-WEST": "1",
        "NORTHAMERICA-NORTHEAST": "1 2", "NORTHAMERICA-SOUTH": "1", "SOUTHAMERICA-EAST": "1", "SOUTHAMERICA-WEST": "1", "US-CENTRAL": "1", "US-EAST": "1 4 5",
        "US-SOUTH": "1", "US-WEST": "1 2 3 4",
    }.items() for number in numbers.split()
}

TEXT, FLAG, WHOLE = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0}
FILLED = TEXT | {"pattern": "[^ ]"}
TIME = TEXT | {"pattern": r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?Z$"}
LABELS = {"type": "object", "additionalProperties": TEXT}
REQUEST = {**dict.fromkeys(("requestMethod", "requestUrl", "userAgent", "remoteIp", "serverIp", "referer", "protocol"), TEXT), **dict.fromkeys(("status", "requestSize", "responseSize"), WHOLE)}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def many(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


DATA = shape({"user": FILLED, "project": TEXT | {"pattern": "^[a-z][a-z0-9-]{4,28}[a-z0-9]$"}}, {
    "datasets": many({"datasetId": TEXT | {"pattern": "^[A-Za-z0-9_]{1,1024}$"}, "location": TEXT | {"pattern": "^(US|EU|[a-z]+-[a-z]+[0-9]+)$"}, "tables": many(
        {"tableId": TEXT | {"pattern": r"^[^.`/\\*\n]{1,1024}$"},
         "schema": many({"name": TEXT | {"pattern": "^[A-Za-z_][A-Za-z0-9_]{0,299}$"}, "type": one(*COLUMN_TYPES)}, {"mode": one("NULLABLE", "REQUIRED"), "description": TEXT}) | {"minItems": 1},
         "rows": {"type": ["array", "string"], "items": {"type": "object"}}}, {"description": TEXT, "created": TIME, "modified": TIME},
    )}, {"description": TEXT}),
    "buckets": many({"bucketName": TEXT, "location": one(*LOCATIONS), "timeCreated": TIME, "objects": many(
        {"objectName": TEXT, "contentType": FILLED, "text": TEXT, "timeCreated": TIME}, {"generation": TEXT | {"pattern": "^[1-9][0-9]*$"}},
    )}, {"uniformBucketLevelAccess": FLAG}),
    "logs": many({"logName": TEXT, "timestamp": TIME, "severity": one(*SEVERITIES), "insertId": FILLED, "resource": shape({"type": FILLED, "labels": LABELS}, {})},
                 {"textPayload": TEXT, "jsonPayload": {"type": "object"}, "protoPayload": {"type": "object"}, "labels": LABELS, "httpRequest": shape({}, REQUEST), "trace": TEXT}),
    "instances": many({"name": TEXT | {"pattern": "^[a-z]([a-z0-9-]{0,61}[a-z0-9])?$"}, "zone": TEXT | {"pattern": "^[a-z]+-[a-z]+[0-9]+-[a-z]$"}, "id": TEXT | {"pattern": "^[1-9][0-9]*$"},
                       "machineType": FILLED, "status": one("RUNNING", "TERMINATED"), "createTime": TIME}, {}),
})
# The fields of a log entry, those of an object under it; None: any key, whose absence is not a default value.
FIELDS = {"insertId": TEXT, "logName": TEXT, "severity": one(*SEVERITIES), "timestamp": TIME, "textPayload": TEXT, "trace": TEXT, "jsonPayload": None, "protoPayload": None, "labels": None,
          "resource": {"type": TEXT, "labels": None}, "httpRequest": REQUEST}
COMPARES = {"=": eq, ":": eq, "!=": ne, "<": lt, "<=": le, ">": gt, ">=": ge}
FILTER = re.compile(r"""(?P<space>(?:\s|--[^\n]*)+)|(?P<op>!=|<=|>=|=~|!~|[=<>:(),])|(?P<word>(?:"(?:[^"\\]|\\.)*"|[^\s"()=<>!~:,])+)""", re.DOTALL)


def moment(said: str) -> datetime:
    return datetime.fromisoformat(said).astimezone(UTC)


def listed(names: Any) -> str:
    return ", ".join(sorted(names)[:20]) or "none"


def unique(what: str, names: list) -> None:
    if again := {str(name) for name in names if names.count(name) > 1} if len(set(names)) != len(names) else None:
        raise ValueError(f"{what}: there twice: {listed(again)}")


def bucket_problem(name: str) -> str | None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,220}[a-z0-9]", name) or max(map(len, name.split("."))) > 63 or "" in name.split("."):
        return "a bucket's name has 3 to 63 characters, lowercase letters, digits, - _ and ., and begins and ends with a letter or digit"
    if re.fullmatch(r"\d+(\.\d+){3}", name) or name.startswith("goog") or re.search("google|g00gle", name):
        return "a bucket's name is not an IP address, does not begin with goog and does not contain google"
    return "a bucket's name with a dot is a domain, which must be verified; use one without" if "." in name else None


def object_problem(name: str) -> str | None:
    if not 1 <= len(name.encode()) <= 1024 or re.search("[\r\n]", name) or name in (".", "..") or name.startswith(".well-known/acme-challenge/"):
        return "an object's name has 1 to 1024 bytes, no line break, and is not . or .. or in .well-known/acme-challenge/"
    return None


def integer(name: str, said: str) -> int:
    if not re.fullmatch(r"(-?[0-9]{1,99})?", said):
        raise ToolError(f"Invalid value for {name}: {said!r} is not a whole number")
    return int(said or 0)


def page(items: list, key: Callable, size: int | None, most: int, token: str, down: bool = False) -> tuple[list, dict]:
    """The items after the one the token names, in the order of their keys, and the token of the next page, if there is one."""
    if (size or 0) < 0:
        raise ToolError("pageSize must not be negative")
    items = sorted(items, key=key, reverse=down)
    if token:
        try:
            last = json.loads(base64.urlsafe_b64decode(token.encode()))
            items = [item for item in items if (key(item) < last if down else key(item) > last)]
        except (ValueError, TypeError, RecursionError):
            raise ToolError("Invalid pageToken; pass the nextPageToken of the previous answer as it is, or none for the first page") from None
    size = min(size or most, most)
    return items[:size], {"nextPageToken": base64.urlsafe_b64encode(json.dumps(key(items[size - 1])).encode()).decode()} if len(items) > size else {}


# BigQuery's values.


def cell(value: Any, column: sql.Column) -> Any:
    """A value of the data as sql.py holds it: a ValueError when it is not of the column's type."""
    kind = sql.kind(column.type)
    if value is None:
        if column.required:
            raise ValueError("NULL in a REQUIRED column")
    elif kind == "INT" and type(value) is int and -2**63 <= value < 2**63 or kind == "BOOL" and isinstance(value, bool) or kind == "STR" and isinstance(value, str):
        return value
    elif kind == "FLOAT" and type(value) in (int, float):
        return sql.floating(value)
    elif kind == "DEC" and (type(value) in (int, float) or isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,29}(\.[0-9]{1,9})?", value)):
        return sql.dec(sql.exact(sql.floating(value) if isinstance(value, float) else value), column.type)
    elif kind in sql.DATES and isinstance(value, str) and (kind != "DATE" or len(value) == 10):
        return sql.read_date(value, kind, sql.BIGQUERY)
    else:
        raise ValueError(f"{value!r} is not a {column.type}")
    return None


def from_csv(value: str, column: sql.Column) -> Any:
    kind = sql.kind(column.type)
    if not value or kind not in ("INT", "FLOAT", "BOOL"):
        return value or None
    if kind == "BOOL":
        return {"true": True, "false": False}[value.lower()]
    if not re.fullmatch(r"-?[0-9]{1,19}" if kind == "INT" else r"-?[0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?", value):
        raise ValueError(f"{value!r} is not a number")
    return int(value) if kind == "INT" else float(value)


def stored(value: Any) -> Any:
    """A value of sql.py as the data holds it."""
    return value if value is None or isinstance(value, int | float | str) else sql.text(value, "TIMESTAMP" if getattr(value, "tzinfo", None) else "", sql.BIGQUERY)


def fields(columns: list[sql.Column]) -> list[dict]:
    names = {type_: name for name, type_ in COLUMN_TYPES.items()}
    return [{"name": column.name.shown, "type": names[("DEC", 38, 9) if sql.kind(column.type) == "DEC" else column.type], "mode": "NULLABLE"} for column in columns]


def virtual(columns: list[str], rows: list[tuple]) -> sql.Table:
    types = {"ordinal_position": "INT", "creation_time": "TIMESTAMP"}
    return sql.Table([sql.Column(sql.Name(name), types.get(name, "STR")) for name in columns], rows)


# Logging's filters: each part becomes a function from an entry to whether it matches.


def folded(text: str) -> str:
    return unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", text).casefold())


def leaves(value: Any) -> list:
    """The scalars in a value, however deep."""
    found, left = [], [value]
    while left:
        item = left.pop()
        left += item.values() if isinstance(item, dict) else item if isinstance(item, list) else []
        found += [item] if not isinstance(item, dict | list) else []
    return found


def compared(value: Any, op: str, said: str) -> bool:
    """A scalar of an entry with the text of a filter, read as the scalar's type; false when it cannot be."""
    if value is None:
        return op in "=:" and said == "NULL_VALUE"
    if isinstance(value, bool):
        said = {"true": True, "false": False}.get(said.lower())
    elif isinstance(value, int | float):
        said = float(said) if re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d{1,3})?", said, re.ASCII) else None
    elif isinstance(value, str):
        value, said = folded(value), folded(said)
    if said is None:
        return False
    return said in value if op == ":" and isinstance(value, str) else COMPARES[op](value, said)


class Filter:
    def __init__(self, source: str) -> None:
        self.tokens, at = [], 0
        if len(source) > 20_000:
            raise ToolError("The filter is longer than 20,000 characters")
        while at < len(source):
            if not (found := FILTER.match(source, at)):
                raise ToolError(f"Unparseable filter: syntax error at character {at + 1}, {source[at:at + 10]!r}. Put a text with special characters in double quotes")
            at = found.end()
            self.tokens += [(found.lastgroup, found[0])] if found.lastgroup != "space" else []
        self.at = self.depth = 0
        self.tokens.append(("end", "the end"))

    @property
    def now(self) -> str:
        return self.tokens[self.at][1]

    def takes(self, *values: str) -> str | None:
        kind, value = self.tokens[self.at]
        if kind == "end" or value not in values:
            return None
        self.at += 1
        return value

    def fail(self, wanted: str) -> ToolError:
        return ToolError(f"Unparseable filter: expected {wanted} but got {self.now!r}. The form is severity >= ERROR AND jsonPayload.status = \"failed\" AND NOT textPayload:\"retry\"")

    def whole(self) -> Callable:
        test = self.every(self.comparison) if len(self.tokens) > 1 else lambda entry: True
        if self.tokens[self.at][0] != "end":
            raise self.fail("the end")
        return test

    def every(self, part: Callable) -> Callable:
        """Parts joined by AND, or by nothing, each of them parts joined by OR."""
        tests = []
        while not tests or self.takes("AND") or self.tokens[self.at][0] != "end" and self.now not in (")", ","):
            any_of = [self.negated(part)]
            while self.takes("OR"):
                any_of.append(self.negated(part))
            tests.append(any_of)
        return lambda entry: all(any(test(entry) for test in any_of) for any_of in tests)

    def negated(self, part: Callable) -> Callable:
        self.depth += 1
        if self.depth > 50:
            raise ToolError("The filter is nested too deeply")
        kind, value = self.tokens[self.at]
        if kind == "word" and value[0] == "-" and part == self.comparison:
            self.tokens[self.at:self.at + 1] = [("word", "NOT")] + ([("word", value[1:])] if value[1:] else [])
        if self.takes("NOT"):
            inner = self.negated(part)
            test = lambda entry: not inner(entry)  # noqa: E731
        elif self.takes("("):
            test = self.every(part)
            if not self.takes(")"):
                raise self.fail(")")
        else:
            test = part()
        self.depth -= 1
        return test

    def value(self) -> tuple[str, bool]:
        """A text or a bare word, and whether it was in quotes."""
        kind, said = self.tokens[self.at]
        if kind != "word" or said in ("AND", "OR", "NOT") or '"' in said and not re.fullmatch(r'"(?:[^"\\]|\\.)*"', said, re.DOTALL):
            raise self.fail("a value, in double quotes when it has special characters,")
        self.at += 1
        if said[0] != '"':
            return said, False
        escapes = {"n": "\n", "t": "\t", "r": "\r"}
        return re.sub(r"\\(.)", lambda found: escapes.get(found[1], found[1]), said[1:-1], flags=re.DOTALL), True

    def comparison(self) -> Callable:
        name, after = self.now, self.tokens[self.at + 1][1] if self.tokens[self.at][0] == "word" else ""
        if after == "(" and name not in ("AND", "OR", "NOT"):
            return self.function(name)
        if after in ("=~", "!~"):
            raise ToolError(f"{after} is not supported here: no regular expression is run. Use : for a part of a text, joined with AND and OR")
        if after not in ("=", "!=", "<", "<=", ">", ">=", ":"):
            said, _ = self.value()
            return lambda entry: any(compared(value, ":", said) for value in leaves(entry))
        self.at += 2
        path = [re.sub(r"\\(.)", r"\1", part[1:-1]) if part[0] == '"' else part for part in re.findall(r'"(?:[^"\\]|\\.)*"|[^."]+', name)]
        kind = self.field(path)
        parts = lambda: self.compare(path, kind, after)  # noqa: E731
        if self.takes("("):
            test = self.every(parts)
            if not self.takes(")"):
                raise self.fail(")")
            return test
        return parts()

    def function(self, name: str) -> Callable:
        if name.lower() != "log_id":
            raise ToolError(f"The function {name} is not supported here. Use comparisons, \"a text\" alone for one in any field, or log_id(\"name\")")
        self.at += 2
        said, _ = self.value()
        if not self.takes(")"):
            raise self.fail(")")
        return lambda entry: folded(unquote(entry["logName"].split("/logs/")[1])) == folded(said)

    def field(self, path: list[str]) -> Any:
        """The schema of the field, None for one of any type; its first names in ``path`` as they are written in an entry."""
        known: Any = FIELDS
        for at, part in enumerate(path):
            if known is None:
                return None
            names = {name.lower(): name for name in known} if not isinstance(known.get("type"), str) else {}
            if part.lower() not in names:
                there = f"has {', '.join(names.values())}" if names else "is a single value"
                raise ToolError(f"Field not found: '{'.'.join(path)}'. {'.'.join(path[:at]) or 'A log entry'} {there}")
            path[at] = names[part.lower()]
            known = known[path[at]]
        return known if known is not None else "map"

    def compare(self, path: list[str], kind: Any, op: str) -> Callable:
        said, quoted = self.value()

        if self.now == ":" and not quoted:
            raise ToolError(f"Unparseable filter: a value with a colon, such as a time, must be in double quotes: {'.'.join(path)}{op}\"{said}:...\"")

        def found(entry: dict) -> list:
            """The values at the path, more than one when a list is on the way."""
            values = [entry]
            for part in path:
                objects = [item for value in values for item in (value if isinstance(value, list) else [value]) if isinstance(item, dict)]
                values = [value for item in objects for key, value in item.items() if key == part or path[0] == "protoPayload" and key.lower() == part.lower()]
            return [item for value in values for item in (value if isinstance(value, list) else [value])]

        if said == "*" and op == ":" and not quoted:
            return lambda entry: bool(found(entry))
        if kind == "map" or isinstance(kind, dict) and not isinstance(kind.get("type"), str):
            raise ToolError(f"{'.'.join(path)} holds fields of its own: name one, as in {'.'.join(path)}.name = \"value\", or use {'.'.join(path)}:* to test that it is there")
        if kind == FIELDS["severity"]:
            if said.upper() not in SEVERITIES:
                raise ToolError(f"Invalid severity {said!r}; it is one of {', '.join(SEVERITIES)}")
            return lambda entry: compared(SEVERITIES[entry["severity"]], op, str(SEVERITIES[said.upper()]))
        if kind == TIME:
            try:
                if op == ":" or not re.fullmatch(r"\d{4}-\d\d-\d\d([Tt]\d\d:\d\d:\d\d(\.\d{1,9})?([Zz]|[+-]\d\d:\d\d))?", said, re.ASCII):
                    raise ValueError
                bound = moment(said if len(said) > 10 else f"{said}T00:00:00Z").isoformat(timespec="microseconds")
            except (ValueError, OverflowError):
                raise ToolError(f"Invalid comparison of timestamp with {said!r}: use =, <, <=, > or >= and a time such as \"2025-08-19T11:30:00Z\" or \"2025-08-19\"") from None
            return lambda entry: compared(moment(entry["timestamp"]).isoformat(timespec="microseconds"), op, bound)
        default = "" if kind == TEXT else 0

        def test(entry: dict) -> bool:
            values = found(entry) or ([default] if kind is not None else [])
            return any(compared(item, op, said) and not (item is None and quoted) for item in values if not isinstance(item, dict | list))

        return test


class GoogleCloud(App):
    def __init__(self, state: dict[str, Any], today: Any) -> None:
        super().__init__(state, today)
        self.now = f"{today.isoformat()}T00:00:00Z"
        # Until the run ends: a query's columns, rows and location by its job's id, and a machine's operation and its zone by the operation's name.
        self.jobs: dict[str, tuple] = {}
        self.operations: dict[str, tuple] = {}

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.datasets = {dataset["datasetId"]: dataset for dataset in self.state.get("datasets", [])}
        self.buckets = {bucket["bucketName"]: bucket for bucket in self.state.get("buckets", [])}
        self.logs, self.instances = self.state.get("logs", []), {(machine["zone"], machine["name"]): machine for machine in self.state.get("instances", [])}
        unique("datasets", [dataset["datasetId"] for dataset in self.state.get("datasets", [])])
        unique("buckets", [bucket["bucketName"] for bucket in self.state.get("buckets", [])])
        unique("logs", [(entry["logName"], entry["insertId"]) for entry in self.logs])
        for field in (("zone", "name"), ("id",)):
            unique("instances", [tuple(machine[part] for part in field) for machine in self.state.get("instances", [])])
        spans, times = [], [entry["timestamp"] for entry in self.logs] + [machine["createTime"] for machine in self.instances.values()]
        self.tables: dict[tuple[str, str], sql.Table] = {}
        for name, dataset in self.datasets.items():
            unique(f"the tables of {name}", [table["tableId"] for table in dataset["tables"]])
            for table in dataset["tables"]:
                self.tables[name, table["tableId"]] = self.read(f"{name}.{table['tableId']}", table)
                times += (made := [table[field] for field in ("created", "modified") if field in table])
                spans += [made] if len(made) == 2 else []
        for name, bucket in self.buckets.items():
            unique(f"the objects of {name}", [item["objectName"] for item in bucket["objects"]])
            if wrong := bucket_problem(name) or next(filter(None, (object_problem(item["objectName"]) for item in bucket["objects"])), None):
                raise ValueError(f"buckets: {name}: {wrong}")
            times += [bucket["timeCreated"], *(item["timeCreated"] for item in bucket["objects"])]
            spans += [(bucket["timeCreated"], item["timeCreated"]) for item in bucket["objects"]]
        for entry in self.logs:
            prefix, _, log = entry["logName"].partition("/logs/")
            if prefix != f"projects/{self.state['project']}" or not re.fullmatch(r"[A-Za-z0-9/_.-]{1,511}", unquote(log)) or quote(unquote(log), safe="") != log:
                raise ValueError(f"logs: {entry['logName']} is not projects/{self.state['project']}/logs/ and an id, URL-encoded")
            if sum(payload in entry for payload in ("textPayload", "jsonPayload", "protoPayload")) != 1:
                raise ValueError(f"logs: {entry['insertId']} needs one of textPayload, jsonPayload and protoPayload")
        for time in times:
            if moment(time) > moment(self.now):
                raise ValueError(f"{time} is after the start of the run's date")
        for before, after in spans:
            if moment(before) > moment(after):
                raise ValueError(f"A table is modified, or a bucket's object made, at {after}, before it or the bucket was made, at {before}")

    def read(self, name: str, table: dict) -> sql.Table:
        """A table of the data as sql.py takes it."""
        columns = [sql.Column(sql.Name(column["name"]), COLUMN_TYPES[column["type"]], column.get("mode") == "REQUIRED") for column in table["schema"]]
        unique(f"the columns of {name}", [column.name for column in columns])
        names, rows, from_text = [column["name"] for column in table["schema"]], table["rows"], isinstance(table["rows"], str)
        if from_text:
            reader = csv.reader(io.StringIO(rows.removeprefix("\ufeff"), newline=""), strict=True)
            try:
                header, *lines = reader
                rows = [dict(zip(header, line, strict=True)) for line in lines]
            except (ValueError, csv.Error) as error:
                raise ValueError(f"{name}: its CSV has no header, or a line of another length: {error}") from error
            if sorted(header) != sorted(names):
                raise ValueError(f"{name}: its CSV's header is {header}, its schema's columns are {names}")
        made = []
        for at, row in enumerate(rows, 1):
            if extra := set(row) - set(names):
                raise ValueError(f"{name}, row {at}: no such column: {listed(extra)}")
            values = []
            for column in columns:
                value = row.get(column.name.shown)
                try:
                    values.append(cell(from_csv(value, column) if from_text else value, column))
                except (ValueError, KeyError, sql.SqlError) as error:
                    raise ValueError(f"{name}, row {at}, {column.name.shown}: {error}") from error
            made.append(tuple(values))
        return sql.Table(columns, made)

    def own(self, project: str) -> None:
        if project.removeprefix("projects/") != self.state["project"]:
            raise ToolError(f"Permission denied on project '{project}', or it does not exist. {self.state['user']} can use the project {self.state['project']}")

    # BigQuery.

    def dataset(self, project: str, name: str) -> dict:
        self.own(project)
        if name not in self.datasets:
            raise ToolError(f"Not found: Dataset {project}:{name}. The datasets are: {listed(self.datasets)}")
        return self.datasets[name]

    def table(self, project: str, dataset: str, name: str) -> dict:
        tables = {table["tableId"]: table for table in self.dataset(project, dataset)["tables"]}
        if name not in tables:
            raise ToolError(f"Not found: Table {project}:{dataset}.{name}. The dataset's tables are: {listed(tables)}")
        return tables[name]

    def list_dataset_ids(self, projectId: str, pageSize: int = 0, pageToken: str = "") -> dict:
        self.own(projectId)
        found, more = page(list(self.datasets.values()), lambda dataset: dataset["datasetId"], pageSize, PAGE, pageToken)
        return {"datasets": [{"id": dataset["datasetId"], "location": dataset["location"]} for dataset in found], **more}

    def get_dataset_info(self, projectId: str, datasetId: str) -> dict:
        shown = {key: value for key, value in self.dataset(projectId, datasetId).items() if key in ("location", "description")}
        return {"id": f"{self.state['project']}:{datasetId}", "datasetReference": {"datasetId": datasetId, "projectId": self.state["project"]}, **shown}

    def list_table_ids(self, projectId: str, datasetId: str, pageSize: int = 0, pageToken: str = "") -> dict:
        found, more = page(self.dataset(projectId, datasetId)["tables"], lambda table: table["tableId"], pageSize, PAGE, pageToken)
        return {"tables": [{"id": table["tableId"], "type": "TABLE"} for table in found], **more}

    def get_table_info(self, projectId: str, datasetId: str, tableId: str) -> dict:
        found = self.table(projectId, datasetId, tableId)
        times = {name: str(int(moment(found[key]).timestamp() * 1000)) for key, name in (("created", "creationTime"), ("modified", "lastModifiedTime")) if key in found}
        return {
            "id": f"{self.state['project']}:{datasetId}.{tableId}", "tableReference": {"projectId": self.state["project"], "datasetId": datasetId, "tableId": tableId}, "type": "TABLE",
            **({"description": found["description"]} if "description" in found else {}), "schema": {"fields": [{"mode": "NULLABLE"} | column for column in found["schema"]]},
            "numRows": str(len(self.tables[datasetId, tableId].rows)), "location": self.datasets[datasetId]["location"], **times,
        }

    def path(self, parts: tuple) -> tuple[str, str]:
        """The dataset and the table that a statement names."""
        names = [part.shown for part in parts]
        if len(names) == 3 and names[1].upper() != "INFORMATION_SCHEMA" or len(names) > 3:
            self.own(names.pop(0))
        if len(names) == 1:
            raise ToolError(f'Table "{names[0]}" must be qualified with a dataset (e.g. dataset.table)')
        if "*" in names[-1]:
            raise ToolError("Wildcard tables are not supported here; join the tables with UNION ALL")
        return names[0], ".".join(names[1:])

    def catalog(self, parts: tuple) -> sql.Table:
        dataset, name = self.path(parts)
        project, view = self.state["project"], name.upper()
        if view.startswith("INFORMATION_SCHEMA") and dataset.lower().startswith("region-"):
            found = [item for item in self.datasets.values() if item["location"].lower() == dataset.lower().removeprefix("region-")]
            if not found:
                raise ToolError(f"{project} has no dataset in {dataset}. Its datasets are in: {listed({item['location'] for item in self.datasets.values()})}")
        else:
            found = [self.dataset(project, dataset)]
        self.locations.add(found[0]["location"])
        head, tables = ("table_catalog", "table_schema", "table_name"), [((project, item["datasetId"], table["tableId"]), table) for item in found for table in item["tables"]]
        if view == "INFORMATION_SCHEMA.TABLES":
            return virtual([*head, "table_type", "creation_time"], [(*path, "BASE TABLE", moment(table["created"]) if "created" in table else None) for path, table in tables])
        if view == "INFORMATION_SCHEMA.COLUMNS":
            rows = [(*path, column.name.shown, at, "NO" if column.required else "YES", sql.BIGQUERY.shown[sql.kind(column.type)])
                    for path, _ in tables for at, column in enumerate(self.tables[path[1:]].columns, 1)]
            return virtual([*head, "column_name", "ordinal_position", "is_nullable", "data_type"], rows)
        if view.startswith("INFORMATION_SCHEMA"):
            raise ToolError(f"{name} is not supported here; INFORMATION_SCHEMA has TABLES and COLUMNS")
        self.table(project, dataset, name)
        return self.tables[dataset, name]

    def query(self, project: str, query: str, dry: bool, reads: bool) -> dict:
        self.own(project)
        self.locations: set[str] = set()
        try:
            done = sql.run(query, sql.BIGQUERY, self.catalog, moment(self.now).replace(tzinfo=None), self.state["user"])
        except sql.SqlError as error:
            raise ToolError(str(error)) from None
        if len(self.locations) > 1:
            raise ToolError(f"The datasets of a query must be in one location; these are in {listed(self.locations)}")
        if reads and done.kind != "SELECT":
            raise ToolError(f"Only SELECT statements are allowed in execute_sql_readonly, not {done.kind}; use execute_sql")
        location = next(iter(self.locations), "US")
        if done.kind == "SELECT":
            names = [column.name for column in done.columns]
            if again := next((name.shown for name in names if names.count(name) > 1), None):
                raise ToolError(f"Duplicate column names in the result are not supported. Found duplicate(s): {again}. Give each its own name with AS")
            if dry:
                return {"jobComplete": True, "schema": {"fields": fields(done.columns)}}
            job = ""
            if len(done.rows) > MOST_ROWS:
                self.jobs[job := f"job_{self.new_number():024}"] = done.columns, done.rows, location
            return self.answer(done.columns, done.rows, 0, MOST_ROWS, job, location)
        if dry:
            return {"jobComplete": True}
        dataset, name = self.path(done.path)
        if name.upper().startswith("INFORMATION_SCHEMA"):
            raise ToolError("INFORMATION_SCHEMA is read-only")
        if done.affected:
            table = self.table(project, dataset, name)
            table["rows"] = [{column.name.shown: stored(value) for column, value in zip(done.columns, row, strict=True)} for row in done.rows]
            table["modified"] = self.now
        self.jobs[job := f"job_{self.new_number():024}"] = [], [], location
        return {"jobComplete": True, "jobId": job, "location": location, "numDmlAffectedRows": str(done.affected)}

    def answer(self, columns: list, rows: list, start: int, count: int, job: str, location: str) -> dict:
        end = start + count
        return {
            "jobComplete": True, "schema": {"fields": fields(columns)},
            "rows": [{"f": [{"v": None if value is None else sql.text(value, column.type, sql.BIGQUERY)} for column, value in zip(columns, row, strict=True)]} for row in rows[start:end]],
            "totalRows": str(len(rows)), **({"jobId": job, "location": location} if job else {}), **({"pageToken": f"{job}-{end}"} if job and end < len(rows) else {}),
        }

    def execute_sql_readonly(self, projectId: str, query: str, dryRun: bool = False, jobTimeoutMs: str = "", labels: dict | None = None, timeoutMs: int = 0) -> dict:
        return self.query(projectId, query, dryRun, True)

    def execute_sql(self, projectId: str, query: str, dryRun: bool = False, jobTimeoutMs: str = "", labels: dict | None = None, timeoutMs: int = 0) -> dict:
        return self.query(projectId, query, dryRun, False)

    def get_query_results(self, projectId: str, jobId: str, location: str, maxResults: int = MOST_ROWS, pageToken: str = "", startIndex: str = "", timeoutMs: int = 0) -> dict:
        self.own(projectId)
        columns, rows, where = self.jobs.get(jobId, ([], [], ""))
        if where.lower() != location.lower() or not where:
            raise ToolError(f"Not found: Job {projectId}:{location}.{jobId}. A jobId and its location are in the answer of execute_sql when it has more rows than it returned")
        start = integer("startIndex", startIndex)
        if pageToken:
            if not (found := re.fullmatch(rf"{jobId}-([0-9]{{1,18}})", pageToken)):
                raise ToolError("Invalid pageToken; pass the one of the previous answer for this job as it is")
            start = int(found[1])
        if start < 0:
            raise ToolError("startIndex must not be negative")
        return self.answer(columns, rows, start, min(maxResults or MOST_ROWS, MOST_ROWS), jobId, where)

    # Cloud Storage.

    def bucket(self, name: str) -> dict:
        if name not in self.buckets:
            raise ToolError(f"The specified bucket does not exist: {name}. list_buckets gives the project's")
        return self.buckets[name]

    def item(self, bucket: str, name: str) -> dict:
        if not (found := next((item for item in self.bucket(bucket)["objects"] if item["objectName"] == name), None)):
            raise ToolError(f"No such object: {bucket}/{name}. list_objects gives the bucket's")
        return found

    def list_buckets(self, projectId: str, pageSize: int = 0, pageToken: str = "", prefix: str = "") -> dict:
        self.own(projectId)
        found, more = page([bucket for name, bucket in self.buckets.items() if name.startswith(prefix)], lambda bucket: bucket["bucketName"], pageSize, 1000, pageToken)
        return {"bucketNames": [bucket["bucketName"] for bucket in found], "buckets": [{
            "bucketName": bucket["bucketName"], "project": self.state["project"], "location": bucket["location"], "locationType": LOCATIONS[bucket["location"]], "storageClass": "STANDARD",
            "timeCreated": bucket["timeCreated"], "ubla": {"enabled": bucket.get("uniformBucketLevelAccess", False)},
        } for bucket in found], **more}

    def create_bucket(self, projectId: str, bucketName: str, location: str = "US", uniformBucketLevelAccess: bool = False) -> dict:
        self.own(projectId)
        if wrong := bucket_problem(bucketName):
            raise ToolError(f"Invalid bucket name: '{bucketName}': {wrong}")
        if bucketName in self.buckets:
            raise ToolError(f"Your previous request to create the named bucket succeeded and you already own it: {bucketName}")
        location = location or "US"
        if location.upper() not in LOCATIONS:
            raise ToolError(f"The specified location constraint is not valid: {location}. It is one of {', '.join(LOCATIONS)}")
        self.state.setdefault("buckets", []).append({
            "bucketName": bucketName, "location": location.upper(), "timeCreated": self.now, "objects": [], **({"uniformBucketLevelAccess": True} if uniformBucketLevelAccess else {}),
        })
        return {}

    def list_objects(self, bucketName: str, pageSize: int = 0, pageToken: str = "", prefix: str = "", recursive: bool = False) -> dict:
        items = {}
        for item in self.bucket(bucketName)["objects"]:
            name = item["objectName"]
            folder, deeper, _ = name[len(prefix):].partition("/")
            if name.startswith(prefix):
                items |= {prefix + folder + "/": None} if deeper and not recursive else {name: item}
        found, more = page(list(items), str, pageSize, 1000, pageToken)
        objects = [items[name] for name in found if items[name]]
        return {"objectNames": [item["objectName"] for item in objects], "objects": [{
            "bucketName": bucketName, "objectName": item["objectName"], "contentType": item["contentType"], "size": str(len(item["text"].encode())), "generation": self.generation(item),
            "storageClass": "STANDARD", "timeCreated": item["timeCreated"],
        } for item in objects], "prefixes": [name for name in found if not items[name]], **more}

    def generation(self, item: dict) -> str:
        return item.get("generation", str(int(moment(item["timeCreated"]).timestamp()) * 10**6))

    def read_object(self, bucketName: str, objectName: str, contentType: str = "", generation: str = "", readLimit: str = "", readOffset: str = "") -> str:
        found = self.item(bucketName, objectName)
        if integer("generation", generation) not in (0, int(self.generation(found))):
            raise ToolError(f"No such object: {bucketName}/{objectName}#{generation}. The bucket keeps only the latest, {self.generation(found)}")
        content, start, limit = found["text"].encode(), integer("readOffset", readOffset), integer("readLimit", readLimit)
        if limit < 0 or start > len(content):
            raise ToolError(f"readLimit must not be negative, and readOffset not beyond the object's {len(content)} bytes")
        content = content[start if start >= 0 else max(len(content) + start, 0):][:limit or None]
        if len(content) > MOST_BYTES:
            raise ToolError("OutOfRange: the object is larger than 8 MiB; read it in parts with readOffset and readLimit")
        try:
            return content.decode()
        except UnicodeDecodeError:
            raise ToolError("readOffset or readLimit cuts a letter of more than one byte in two; move it by 1 to 3 bytes") from None

    def write_text(self, bucketName: str, objectName: str, textContent: str, contentType: str = "") -> dict:
        bucket, contentType = self.bucket(bucketName), contentType or "text/plain"
        if wrong := object_problem(objectName):
            raise ToolError(f"Invalid object name: {wrong}")
        if not re.fullmatch(r"[\w.+-]+/[\w.+-]+(\s*;[^\r\n]*)?", contentType, re.ASCII):
            raise ToolError(f"Invalid contentType {contentType!r}; it is a media type such as text/plain or application/json")
        before = [item for item in bucket["objects"] if item["objectName"] == objectName]
        generation = max([int(moment(self.now).timestamp()) * 10**6 + self.new_number(), *(int(self.generation(item)) + 1 for item in before)])
        bucket["objects"] = [item for item in bucket["objects"] if item["objectName"] != objectName]
        bucket["objects"].append({"objectName": objectName, "contentType": contentType, "text": textContent, "timeCreated": self.now, "generation": str(generation)})
        return {"bucketName": bucketName, "objectName": objectName, "generation": str(generation), "sizeBytes": str(len(textContent.encode()))}

    def delete_object(self, bucketName: str, objectName: str) -> dict:
        self.bucket(bucketName)["objects"].remove(self.item(bucketName, objectName))
        return {}

    # Cloud Logging.

    def list_log_entries(self, resourceNames: list, filter: str = "", orderBy: str = "timestamp asc", pageSize: int = 0, pageToken: str = "", projectIds: list | None = None) -> dict:
        if not (names := resourceNames + [f"projects/{name}" for name in projectIds or []]):
            raise ToolError(f"resourceNames is required, such as [\"projects/{self.state['project']}\"]")
        for name in names:
            self.parent(name)
        if orderBy not in ("timestamp asc", "timestamp desc", ""):
            raise ToolError(f"Invalid orderBy {orderBy!r}; it is \"timestamp asc\" or \"timestamp desc\"")
        test = Filter(filter).whole()
        # An entry's place: its time, to the microsecond, its insertId, and its log, for insertId is unique only in that.
        found, more = page([entry for entry in self.logs if test(entry)], lambda entry: [moment(entry["timestamp"]).isoformat(timespec="microseconds"), entry["insertId"], entry["logName"]],
                           pageSize or 50, 1000, pageToken, orderBy == "timestamp desc")
        return {"entries": found, **more}

    def parent(self, name: str) -> None:
        if not re.fullmatch(r"projects/[^/]+", name):
            raise ToolError(f"{name} is not supported here; the name is projects/{self.state['project']}, without a location, bucket or view")
        self.own(name)

    def list_log_names(self, parent: str, pageSize: int = 0, pageToken: str = "", resourceNames: list | None = None) -> dict:
        for name in [parent, *(resourceNames or [])]:
            self.parent(name)
        found, more = page(list({entry["logName"] for entry in self.logs}), str, max(pageSize, 0), 1000, pageToken)
        return {"logNames": found, **more}

    def logging_write_log(self, log_name: str, message: str, severity: str = "INFO") -> str:
        if not re.fullmatch(r"[A-Za-z0-9/_.-]{1,511}", log_name) or log_name.startswith("projects/"):
            raise ToolError("Error writing log: log_name is the log's id alone, letters, digits and / _ - ., without projects/", flagged=False)
        severity = severity or "INFO"
        if severity.upper() not in SEVERITIES:
            raise ToolError(f"Error writing log: severity is one of {', '.join(SEVERITIES)}, not {severity!r}", flagged=False)
        name, taken = f"projects/{self.state['project']}/logs/{quote(log_name, safe='')}", {entry["insertId"] for entry in self.logs}
        while (made := f"entry{self.new_number():09}") in taken:
            pass
        self.state.setdefault("logs", []).append({
            "logName": name, "timestamp": self.now, "severity": severity.upper(), "insertId": made,
            "resource": {"type": "global", "labels": {"project_id": self.state["project"]}}, "textPayload": message,
        })
        return f"Successfully wrote log entry to '{log_name}' with severity '{severity}'"

    # Compute Engine.

    def machine(self, project: str, zone: str, name: str) -> dict:
        self.own(project)
        if (zone, name) not in self.instances:
            raise ToolError(f"The resource 'projects/{project}/zones/{zone}/instances/{name}' was not found. list_instances gives the machines of a zone")
        return self.instances[zone, name]

    def basics(self, machine: dict) -> dict:
        return {key: machine[key] for key in ("name", "id", "status", "machineType", "createTime")}

    def list_instances(self, project: str, zone: str, pageSize: int = 0, pageToken: str = "") -> dict:
        self.own(project)
        if not re.fullmatch("[a-z]+-[a-z]+[0-9]+-[a-z]", zone):
            raise ToolError(f"Invalid value for field 'zone': '{zone}'. A zone is a region and a letter, such as us-central1-a")
        found, more = page([machine for (there, _), machine in self.instances.items() if there == zone], lambda machine: machine["name"], pageSize, 500, pageToken)
        return {"instances": [self.basics(machine) for machine in found], **more}

    def get_instance_basic_info(self, project: str, zone: str, name: str) -> dict:
        return self.basics(self.machine(project, zone, name))

    def switched(self, project: str, zone: str, name: str, before: str, after: str) -> dict:
        machine = self.machine(project, zone, name)
        if machine["status"] != before:
            raise ToolError(f"The instance {name} is {machine['status']}, not {before}, so nothing was done")
        machine["status"] = after
        made = f"operation-{(number := self.new_number()):09}"
        self.operations[made] = zone, {"name": made, "id": str(number), "status": "DONE", "createTime": self.now}
        return {"operationName": made}

    def start_instance(self, project: str, zone: str, name: str) -> dict:
        return self.switched(project, zone, name, "TERMINATED", "RUNNING")

    def stop_instance(self, project: str, zone: str, name: str) -> dict:
        return self.switched(project, zone, name, "RUNNING", "TERMINATED")

    def get_zone_operation(self, project: str, zone: str, name: str) -> dict:
        self.own(project)
        where, operation = self.operations.get(name, ("", {}))
        if where != zone or not operation:
            raise ToolError(f"The resource 'projects/{project}/zones/{zone}/operations/{name}' was not found")
        return operation
