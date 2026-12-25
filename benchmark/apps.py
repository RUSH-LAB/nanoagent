"""The simulated apps a case comes with: a Drive or a mailbox the agent reaches through its connector's tools (MCP).

An app is one folder, apps/<app>/, of two files:

  * ``connector.json``: what the real connector answers to MCP's initialize and tools/list, copied from it:
    ``serverInfo``, maybe ``instructions``, and ``tools`` (names, descriptions, input schemas). ``{{key}}`` in it is
    a text the case's data holds at its top level (``{{user}}``, the account's email).
  * ``app.py``: one subclass of :class:`App`, with a method for each tool.

A case names its apps and the data each starts with (``"apps"``, plugins.use_cases). Every run loads that data
afresh (:func:`load`) and serves it from this process, outside the harness's sandbox (:class:`Connectors`): the
harness starts, as an MCP server, RELAY, which only copies bytes between it and a Unix socket in the run's temp
folder, so nothing in the sandbox holds the app's data or code. The run's folder gets, for each app,
apps/<app>/calls.jsonl, every call as it was made (``{"tool", "arguments", "result", "is_error"}``), and
apps/<app>/state.json, the data as the calls left it, in the form of the case's data file.

Apps a case gives one data file share one ``state``, such as a Drive and the Sheets in it: what one changes the others
hold too, a failed call puts it back for all, and each writes the same state.json. ``App.apps`` is how they find one
another. An app with a data file of its own knows of no other.
"""

import copy
import importlib.util
import inspect
import json
import re
import socketserver
import sys
import threading
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import plugins

# The MCP protocol versions with this handshake (modelcontextprotocol.io/specification/versioning), newest first.
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
# JSON Schema's types, as Python reads them from JSON.
TYPES = {"string": str, "boolean": bool, "integer": int, "number": (int, float), "array": list, "object": dict, "null": type(None)}
# The JSON Schema keywords problem() checks, and those that only describe, as any that begins with x- does.
CHECKED = {
    *("type", "enum", "const", "anyOf", "oneOf", "properties", "required", "additionalProperties", "items", "$ref", "$defs", "format"),
    *("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "minLength", "maxLength", "pattern", "minItems", "maxItems"),
}
DESCRIBES = {"$schema", "$comment", "description", "title", "default", "example", "examples", "deprecated", "readOnly", "writeOnly", "contentEncoding", "contentMediaType"}
# What \s is in JavaScript, as Python's re writes it in brackets.
SPACE = r"\t\n\v\f\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
# The formats that bound an integer, by their bits; any other format (date-time, byte) only describes a text, which the
# app reads.
INTEGERS = {"int32": 32, "int64": 64}
# The most levels a call's arguments may nest, themselves the first: far more than a real tool takes, and few enough for
# Python, which fails on a few hundred (copying them) and on some thousands (reading them).
DEEPEST = 100
# The marks written with a letter, such as the vowel signs of Hindi and Thai; and the letters of the scripts that put no
# space between words, or, as Korean, write what follows a noun with it.
SIGNS = "".join(mark for mark in map(chr, range(0x300, 0xffff)) if unicodedata.category(mark)[0] == "M")
UNSPACED = "\u0e01-\u0e30\u0e32\u0e33\u0e40-\u0e46\u0e81-\u0eb0\u0eb2\u0eb3\u0ec0-\u0ec6\u1000-\u102a\u1780-\u17a2\u3005-\u3007\u3040-\u3098\u309b-\u30ff\u3400-\u9fff\uf900-\ufaff\uac00-\ud7af"
EMAIL = r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
WORD = re.compile(rf"\d+\.\d+(?![\w.])|[{UNSPACED}][{SIGNS}]*|[^\W_{UNSPACED}][^\W_{UNSPACED}{SIGNS}]*(?:[{SIGNS}]+[^\W_{UNSPACED}{SIGNS}]*)*(?:(?:\+\+|#)(?!\w))?")
# Letters that Unicode does not take apart into a plain one and an accent; what is not seen, and vowel points, are dropped.
LETTERS = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ð": "d", "ı": "i", "æ": "ae", "œ": "oe", "þ": "th"} | dict.fromkeys(map(chr, (0xAD, *range(0x300, 0x370), *range(0x591, 0x5BE), *range(0x64B, 0x653), *range(0x200B, 0x2010), 0x2060, 0xFEFF))))
# Words that are not one with a neighbour (no table is not notable), and those whose ending is not a plural's or a verb's.
SMALL = set("a an and as at be but by do for he i if in is it me my no not now of off on one or our out over so the they this to up us we you".split())
WHOLE = set("news canvas lens during evening morning outing wedding earring herring pudding ceiling united rugged ragged wicked crooked naked".split())
ENDINGS = [(re.compile(ending), instead) for ending, instead in (
    (r"(..+(?:[sxz]|[cs]h)|...+o)es", r"\1"), (r"(.+z)zes", r"\1"), (r"(..+)ies", r"\1y"), (r"(.*(?:l|ar|ea|oa|ie))ves", r"\1f"), (r"(.+i)ves", r"\1fe"),
    (r"(..+)ied", r"\1y"), (r"(.)ied", r"\1ie"),
    # taping and taped are of tape, not tap; tapping of tap; cooking of cook, housing of house.
    (r"([^aeiou]*[aeiouy][^aeiouwxy])(?:ing|ed)", r"\1e"), (r"(?![^aeiou]*[aeiouy][^aeiouwxy](?:ing|ed)$)(?=.*[aeiouy].*(?:ing|ed))(...+)(?:ing|ed)", r"\1"),
    (r"(?=.*[aeiouy].*(?:ing|ed))(...+)(?:ing|ed)", r"\1e"), (r"(.*[aeiouy].*([^aeiouy]))\2(?:ing|ed)", r"\1"),
)]

# What the harness starts in the sandbox: its stdin and stdout, copied to and from the app's socket.
RELAY = """
import os, socket, sys, threading
app = socket.socket(socket.AF_UNIX)
app.connect(sys.argv[1])
def answers():
    while data := app.recv(65536):
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
    os._exit(0)
reader = threading.Thread(target=answers)
reader.start()
while data := os.read(0, 65536):
    app.sendall(data)
app.shutdown(socket.SHUT_WR)
"""


class ToolError(Exception):
    """A tool's failure, in the words the real connector answers with. ``flagged`` false: the real one gives it as an
    ordinary result, without MCP's isError. ``keeps`` true: what the tool changed before it failed stays, as when the
    real one makes two requests and the second fails."""

    def __init__(self, text: str, flagged: bool = True, keeps: bool = False) -> None:
        super().__init__(text)
        self.flagged, self.keeps = flagged, keeps


class Server(socketserver.ThreadingUnixStreamServer):
    """An app's socket. Connections made at once wait their turn: the default, 5, refuses more."""

    daemon_threads = True
    request_queue_size = 128


class App:
    """An app's data and its tools. A tool is the method of its name (any character but a letter, digit or _ as _),
    called with the arguments the agent gave, checked against the tool's input schema, and the schema's defaults for
    the others. It returns the text, or the JSON object, the real tool returns, and changes ``state`` in place, or
    raises :class:`ToolError` when it fails, which leaves ``state`` as it was before the call. Any other exception is a
    bug in the app and fails the run."""

    # Its connector.json, as :func:`load` fills it.
    connector: dict[str, Any]
    # False when the real server passes arguments on as sent, neither checked against the schema nor filled with its
    # defaults: each method then takes them as one dict, and answers for whatever is in it.
    checks_arguments = True
    # The apps that share its data, itself among them, by name, as :func:`load` fills it.
    apps: dict[str, "App"]

    def __init__(self, state: dict[str, Any], today: date) -> None:
        # The case's data file, as JSON. What the calls leave of it is the run's state.json.
        self.state = state
        # The run's date, the only clock an app has.
        self.today = today
        self._numbers = 0

    def check_state(self) -> None:
        """A ValueError when ``state`` is not whole and consistent: before the run, and after every call that changed it.
        What the app derives from ``state`` (an index by id), it makes here, and a tool changes only together with ``state``:
        a failed call puts another object in its place."""
        raise NotImplementedError

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The arguments of a call to ``tool`` (its entry in connector.json) as they are to be checked: as the agent
        gave them, unless the real connector accepts other spellings and the app overrides this."""
        return arguments

    def new_number(self) -> int:
        """1, 2, ... in the order asked for: what the ids of new things are made from."""
        self._numbers += 1
        return self._numbers


def types(schema: dict[str, Any]) -> list[str]:
    """The types ``schema`` allows, which it names in a list or alone."""
    return schema["type"] if isinstance(schema["type"], list) else [schema["type"]]


def regex(pattern: str) -> re.Pattern[str]:
    """A schema's pattern, which is JavaScript's, for Python's re: $ is the very end, not also before a last line break,
    \\d and \\w are ASCII, and \\s and the dot are JavaScript's. An re.error for one that re cannot take, or would read
    otherwise: in brackets, \\s beside a hyphen, and \\S without \\s."""
    def python(found: re.Match[str]) -> str:
        token = found[0]
        if token[0] != "[":
            return {"$": r"\Z", ".": r"[^\n\r\u2028\u2029]", r"\s": f"[{SPACE}]", r"\S": f"[^{SPACE}]"}.get(token, token)
        escapes = re.findall(r"\\.", token)
        if r"\S" in escapes and r"\s" not in escapes or re.search(r"-\\s|\\s-(?!\])", token):
            raise re.error("Python cannot write this use of \\s or \\S in brackets")
        return re.sub(r"\\.", lambda escape: SPACE if escape[0] == r"\s" else escape[0], token)

    return re.compile(re.sub(r"\\.|\[(?:\\.|[^\]\\])*\]|[$.]", python, pattern), re.ASCII)


def problem(schema: dict[str, Any], value: Any, name: str, defs: dict[str, Any]) -> str | None:
    """What is wrong with ``value`` by ``schema``, or None. ``defs`` is the tool's schema's $defs, which $ref names.
    A text that cannot be written as UTF-8 (half an emoji) is always wrong."""
    if isinstance(value, str) and re.search(r"[\ud800-\udfff]", value):
        return f"{name}: is not valid Unicode text"
    if "$ref" in schema and (found := problem(defs[schema["$ref"].removeprefix("#/$defs/")], value, name, defs)):
        return found
    if "anyOf" in schema and all(problem(option, value, name, defs) for option in schema["anyOf"]):
        return f"{name}: {json.dumps(value)} matches none of the forms it may take"
    if "oneOf" in schema and sum(not problem(option, value, name, defs) for option in schema["oneOf"]) != 1:
        return f"{name}: {json.dumps(value)} does not match exactly one of the forms it may take"
    if "type" in schema and not any(isinstance(value, TYPES[kind]) and (kind == "boolean" or not isinstance(value, bool)) for kind in types(schema)):
        return f"{name}: must be of type {' or '.join(types(schema))}, not {json.dumps(value)}"
    if "enum" in schema and value not in schema["enum"]:
        return f"{name}: must be one of {json.dumps(schema['enum'])}, not {json.dumps(value)}"
    if "const" in schema and (value != schema["const"] or isinstance(value, bool) != isinstance(schema["const"], bool)):
        return f"{name}: must be {json.dumps(schema['const'])}, not {json.dumps(value)}"
    if schema.get("format") in INTEGERS and isinstance(value, int) and not -(limit := 2 ** (INTEGERS[schema["format"]] - 1)) <= value < limit:
        return f"{name}: {value} is out of range for {schema['format']}"
    if isinstance(value, int | float) and not isinstance(value, bool):
        if "minimum" in schema and not value >= schema["minimum"]:
            return f"{name}: must be {schema['minimum']} or more, not {json.dumps(value)}"
        if "maximum" in schema and not value <= schema["maximum"]:
            return f"{name}: must be {schema['maximum']} or less, not {json.dumps(value)}"
        if "exclusiveMinimum" in schema and not value > schema["exclusiveMinimum"]:
            return f"{name}: must be more than {schema['exclusiveMinimum']}, not {json.dumps(value)}"
        if "exclusiveMaximum" in schema and not value < schema["exclusiveMaximum"]:
            return f"{name}: must be less than {schema['exclusiveMaximum']}, not {json.dumps(value)}"
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            return f"{name}: must have at least {schema['minLength']} characters, not {len(value)}"
        if len(value) > schema.get("maxLength", len(value)):
            return f"{name}: must have at most {schema['maxLength']} characters, not {len(value)}"
        if "pattern" in schema and not regex(schema["pattern"]).search(value):
            return f"{name}: {json.dumps(value)} does not match the pattern {schema['pattern']}"
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            return f"{name}: must have at least {schema['minItems']} items, not {len(value)}"
        if len(value) > schema.get("maxItems", len(value)):
            return f"{name}: must have at most {schema['maxItems']} items, not {len(value)}"
        return next(filter(None, (problem(schema.get("items", {}), item, f"{name}[{index}]", defs) for index, item in enumerate(value))), None)
    if isinstance(value, dict):
        known, extra = schema.get("properties", {}), schema.get("additionalProperties", True)
        for key in schema.get("required", []):
            if key not in value:
                return f"{name}: {key} is required"
        for key, item in value.items():
            if found := problem({}, key, f"a key of {name}", defs):
                return found
            if key not in known and extra is False:
                return f"{name}: there is no {key}; it takes {', '.join(known) or 'nothing'}"
            if found := problem(known.get(key, extra if isinstance(extra, dict) else {}), item, key, defs):
                return found
    return None


def cut(line: bytes) -> tuple[bytes, bool]:
    """A JSON-RPC message with null for each list and object nested deeper than DEEPEST in its params' arguments, so that
    what is left can be read, and whether there were any."""
    kept, end, level = [], 0, 0
    for token in re.finditer(rb'"[^"\\]*(?:\\.[^"\\]*)*"?|[][{}]', line):
        if token[0] in (b"[", b"{"):
            level += 1
            if level == DEEPEST + 3:  # the message and its params are two levels of their own
                kept += [line[end:token.start()], b"null"]
        elif token[0] in (b"]", b"}"):
            level -= 1
            if level == DEEPEST + 2:
                end = token.end()
    return b"".join([*kept, line[end:]]), bool(kept)


def unchecked(schema: dict[str, Any], defs: dict[str, Any]) -> set[str]:
    """What in ``schema`` problem() would pass over or fail on: its unknown keywords, and the known ones in a form it does not take."""
    odd = {keyword for keyword in set(schema) - CHECKED - DESCRIBES if not keyword.startswith("x-")}
    # An older JSON Schema has true here, which says how to read minimum or maximum.
    odd |= {keyword for keyword in ("exclusiveMinimum", "exclusiveMaximum") if isinstance(schema.get(keyword), bool)}
    odd |= {"type"} if "type" in schema and not set(types(schema)) <= set(TYPES) else set()
    odd |= {"items"} if not isinstance(schema.get("items", {}), dict) else set()
    try:
        regex(schema.get("pattern", ""))
    except re.error:
        odd |= {"pattern"}
    odd |= {"$ref"} if "$ref" in schema and schema["$ref"] not in {f"#/$defs/{name}" for name in defs} else set()
    inner = [*schema.get("properties", {}).values(), *schema.get("$defs", {}).values(), *schema.get("anyOf", []), *schema.get("oneOf", []), *(value for key in ("items", "additionalProperties") if isinstance(value := schema.get(key), dict))]
    return odd | {keyword for part in inner for keyword in unchecked(part, defs)}


def words(text: str) -> list[str]:
    """The words of ``text`` in order, as a search compares them: without case, accents and punctuation, 1,200 as 1200. C++,
    C# and 5.1 are words, and so is each letter of a script written without spaces."""
    return [word for _, _, word in spans(text)[1]]


def spans(text: str) -> tuple[str, list[tuple[int, int, str]]]:
    """``text`` without case and accents, and each word of it with where it begins and ends there."""
    plain = unicodedata.normalize("NFC", unicodedata.normalize("NFKD", unicodedata.normalize("NFKD", text).casefold()).translate(LETTERS))
    # we'll is not well.
    plain = re.sub(r"(?<=\d),(?=\d{3}(?!\d))|(?<=\w)['\u2019](?:ll|re|ve|d|m)\b", "", plain)
    return plain, [(*found.span(), found[0]) for found in WORD.finditer(plain)]


@lru_cache(2**16)
def forms(word: str) -> frozenset[str]:
    """What a word is compared by: itself, and what it may be the plural, the -ing or the -ed form of. Some are no words."""
    if not word.isascii() or word in WHOLE or len(word) > 40:
        return frozenset({word})
    single = forms(word[:-1]) if re.fullmatch(r"\w{2,}[^\Ws]s|[^aeiouy\W]{2}s", word) and (len(word) > 3 or not re.search("[aeiouy]", word)) else ()
    return frozenset({word, *single, *(ending.sub(instead, word) for ending, instead in ENDINGS if ending.fullmatch(word))})


@lru_cache(2**16)
def known(text: str) -> tuple[str, frozenset[str]]:
    """The words of ``text``, a NUL before and after each, and all it is found by: their forms, its email addresses, and two
    neighbours as one word, so that Wi-Fi and live stream are also wifi and livestream."""
    plain, found = spans(text)
    pairs = [
        one + other for (_, end, one), (start, _, other) in pairwise(found)
        if re.fullmatch(r"[-_\u2010-\u2013'\u2019.&/]", gap := plain[end:start]) and not (one + other).isdigit() or gap == " " and not {one, other} & SMALL and (one + other).isalpha()
    ]
    return "\0".join(["", *(word for *_, word in found), ""]), frozenset(re.findall(EMAIL, plain)).union(*map(forms, [word for *_, word in found] + pairs))


def terms(query: str) -> list[str]:
    """What ``query`` looks for: each "phrase in quotes" and each other word as it is written there, an email address or Wi-Fi
    whole. What holds no word, such as a lone dash, is left out, and a run of letters written without spaces is every two of them."""
    found = []
    for term in re.findall(r'"[^"]*"|[^\s"]+', re.sub("[\u201c\u201d]", '"', query)):
        said = words(term)
        if term[0] != '"' and len(said) > 2 and all(re.match(f"[{UNSPACED}]", word) for word in said):
            found += map("".join, pairwise(said))
        elif said:
            found.append(term)
    return found


def has(term: str, *texts: str, start: bool = False) -> bool:
    """Whether one of ``texts`` has ``term``, one of :func:`terms`: a phrase in quotes word for word, an email address whole, any
    other whatever its plural, -ing, -ed, hyphens or apostrophes. ``start``: a word that begins with it is enough."""
    said, plain = words(term), spans(term)[0].strip(".,;:!?()<>[]")
    if not said:
        return False
    quoted, whole = term[0] == '"', "\0".join(["", *said, ""])
    for sequence, every in map(known, texts):
        if re.fullmatch(EMAIL, plain):
            if plain in every:
                return True
        elif whole in sequence or start and len(said) == 1 and whole[:-1] in sequence or not quoted and forms("".join(said)) & every:
            return True
        # Words in a row by their forms, looked for only when each is there and one can have another form.
        elif not quoted and len(said) > 1 and any(map(str.isascii, said)) and all(forms(word) & every for word in said):
            among = sequence[1:-1].split("\0")
            if any(all(forms(one) & forms(other) for one, other in zip(among[at:at + len(said)], said)) for at in range(len(among) - len(said) + 1)):
                return True
    return False


def present(query: str, *texts: str, start: bool = False) -> list[str]:
    """The query's terms that the texts have, a word also as one with its neighbour: live stream is in livestream."""
    asked = terms(query)
    whole = [not any(sign in term for sign in '"@') for term in asked]
    pairs = [whole[at] and whole[at + 1] and not {one.casefold(), other.casefold()} & SMALL and has(one + other, *texts) for at, (one, other) in enumerate(pairwise(asked))]
    return [term for at, term in enumerate(asked) if has(term, *texts, start=start) or any(pairs[max(at - 1, 0):at + 1])]


def hits(query: str, *texts: str, start: bool = False) -> int:
    """How many of the query's terms the texts have. Small words, such as is and the, count only when the texts have every term
    or the query has no other: a text is no answer to "what is the wifi password" for its is and the."""
    asked, found = terms(query), present(query, *texts, start=start)
    telling = [term for term in found if term.casefold() not in SMALL]
    return len(found if len(found) == len(asked) or all(term.casefold() in SMALL for term in asked) else telling)


def untouched(now: Any, before: Any, copies: dict[int, Any]) -> bool:
    """Whether ``now`` is as it was when ``before`` was copied from it, ``copies`` that deepcopy's memo: every value the same, and
    every list and object the same one, not an equal one in its place, which what the app derived would not hold."""
    if isinstance(now, dict):
        return copies.get(id(now)) is before and list(now) == list(before) and all(untouched(value, before[key], copies) for key, value in now.items())
    if isinstance(now, list):
        return copies.get(id(now)) is before and len(now) == len(before) and all(untouched(value, before[at], copies) for at, value in enumerate(now))
    return type(now) is type(before) and now == before


def method(tool: str) -> str:
    return re.sub(r"\W", "_", tool)


def load(data: dict[str, dict[str, Any]], today: date) -> dict[str, App]:
    """Each app of ``data`` {name: its data}, for a run on ``today``; those given one object share it. A ValueError when
    an app's data is not consistent, or when its methods are not its connector's tools."""
    apps = {name: made(name, state, today) for name, state in data.items()}
    for app in apps.values():
        app.apps = {name: other for name, other in apps.items() if other.state is app.state}
    for name, app in apps.items():
        try:
            app.check_state()
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"the data of the app {name}: {type(error).__name__}: {error}") from error
    return apps


def made(name: str, data: dict[str, Any], today: date) -> App:
    """The app apps/<name>/ holding ``data``, not checked yet."""
    folder = plugins.APPS / name
    spec = importlib.util.spec_from_file_location(f"app_{method(name)}", folder / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    [cls] = [value for value in vars(module).values() if isinstance(value, type) and issubclass(value, App) and value.__module__ == spec.name]
    app = cls(data, today)
    app.connector = connector(folder, data)
    for tool in app.connector["tools"]:
        schema = tool["inputSchema"]
        if cls.checks_arguments and (keywords := unchecked(schema, schema.get("$defs", {}))):
            raise ValueError(f"{name}'s {tool['name']} has JSON Schema keywords apps.problem does not check: {sorted(keywords)}")
        if not hasattr(cls, method(tool["name"])) or hasattr(App, method(tool["name"])):
            raise ValueError(f"{name}'s app.py has no method {method(tool['name'])} of its own for its tool {tool['name']}")
        # It takes every argument, and does with those that are always there.
        properties, takes = schema.get("properties", {}), inspect.signature(getattr(app, method(tool["name"])))
        for given in (properties, {key for key, value in properties.items() if key in schema.get("required", []) or "default" in value}):
            try:
                takes.bind(**dict.fromkeys(given)) if cls.checks_arguments else takes.bind({})
            except TypeError as error:
                raise ValueError(f"{name}'s method {method(tool['name'])} does not take its tool's arguments {sorted(given)}: {error}") from error
    return app


def connector(folder: Path, data: dict[str, Any]) -> dict[str, Any]:
    """The app's connector.json, each {{key}} in its texts the data's."""

    def filled(value: Any) -> Any:
        if isinstance(value, str):
            return re.sub(r"\{\{(\w+)\}\}", lambda found: data[found.group(1)], value)
        if isinstance(value, list):
            return [filled(item) for item in value]
        return {key: filled(item) for key, item in value.items()} if isinstance(value, dict) else value

    return filled(json.loads((folder / "connector.json").read_text(encoding="utf-8")))


class Connectors:
    """A run's apps, served to its harness and recorded in ``folder``/<app>/ (the run's apps/). ``failure`` is the
    first bug an app hit, which fails the run."""

    def __init__(self, apps: dict[str, App], folder: Path) -> None:
        self.apps, self.folder = apps, folder
        self.failure: str | None = None
        # Set once the states are written: a connection a process of the agent still holds changes nothing more.
        self.closed = False
        # One call at a time, whichever app it is to.
        self.lock = threading.Lock()

    @contextmanager
    def served(self, sockets: Path) -> Iterator[dict[str, dict[str, Any]]]:
        """While the block runs, each app at a Unix socket in ``sockets``, a folder the sandbox may connect in: the
        MCP servers the harness starts, as harnesses.mcp_servers gives them. The state is written when it ends."""
        servers, listening = {}, []
        try:
            for name in self.apps:
                (self.folder / name).mkdir()
                (self.folder / name / "calls.jsonl").touch()
                listening.append(server := Server(str(sockets / f"{name}.sock"), self.handler(name)))
                threading.Thread(target=server.serve_forever, daemon=True).start()
                servers[name] = {"command": sys.executable, "args": ["-I", "-c", RELAY, server.server_address]}
            yield servers
        finally:
            for server in listening:
                server.shutdown()
                server.server_close()
            with self.lock:
                self.closed = True
                for name, app in self.apps.items():
                    (self.folder / name / "state.json").write_text(json.dumps(app.state, indent=2) + "\n", encoding="utf-8")

    def handler(self, name: str) -> type[socketserver.StreamRequestHandler]:
        """A connection to the app ``name``: MCP's stdio transport, one JSON-RPC message a line."""

        class Handler(socketserver.StreamRequestHandler):
            def handle(handler) -> None:
                for line in handler.rfile:
                    if (answer := self.answer(name, line)) is not None:
                        handler.wfile.write(json.dumps(answer).encode() + b"\n")

        return Handler

    def answer(self, name: str, line: bytes) -> dict[str, Any] | None:
        """The answer to one message; None for a notification, which has none."""
        line, deep = cut(line)
        try:
            message = json.loads(line)
        except ValueError:
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if not isinstance(message, dict) or not isinstance(message.get("method"), str) or not isinstance(message.get("params", {}), dict):
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        if "id" not in message:
            return None
        params, known = message.get("params", {}), self.apps[name].connector
        if message["method"] == "initialize":
            asked = params.get("protocolVersion")
            result = {"protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[0], "capabilities": {"tools": {}}, **{key: value for key, value in known.items() if key != "tools"}}
        elif message["method"] == "ping":
            result = {}
        elif message["method"] == "tools/list":
            result = {"tools": known["tools"]}
        elif message["method"] == "tools/call":
            result = self.call(name, params.get("name"), params.get("arguments", {}), deep)
        else:
            return {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": f"Method not found: {message['method']}"}}
        return {"jsonrpc": "2.0", "id": message["id"], "result": result}

    def call(self, name: str, tool: Any, arguments: Any, deep: bool = False) -> dict[str, Any]:
        """One tool call, made and logged: MCP's result, and also as structuredContent when the tool declares an
        output schema, a text in {"result": ...} as FastMCP wraps it: MCP asks for it of every answer that is not an
        isError. ``deep`` when :func:`cut` shortened the arguments, which are then refused."""
        with self.lock:
            if self.closed:
                return {"content": [{"type": "text", "text": "The run has ended"}], "isError": True}
            app = self.apps[name]
            copies: dict[int, Any] = {}
            before = copy.deepcopy(app.state, copies)
            definition = next((known for known in app.connector["tools"] if known["name"] == tool), None)
            structured, failed, flagged = None, False, False
            try:
                try:
                    if definition is None:
                        raise ToolError(f"Unknown tool: {tool!r}")
                    if deep:
                        raise ToolError(f"Invalid arguments for tool {tool}: arguments: nested more than {DEEPEST} levels deep")
                    schema = definition["inputSchema"] if app.checks_arguments else {}
                    known = schema.get("properties", {})
                    given = app.normalize_arguments(definition, copy.deepcopy(arguments)) if isinstance(arguments, dict) else arguments
                    # A tool takes the arguments it names and no others, whether or not its schema says so.
                    if found := problem({"type": "object", **schema, "additionalProperties": not app.checks_arguments}, given, "arguments", schema.get("$defs", {})):
                        raise ToolError(f"Invalid arguments for tool {tool}: {found}")
                    act = getattr(app, method(tool))
                    output = act(**{key: copy.deepcopy(value["default"]) for key, value in known.items() if "default" in value} | given) if app.checks_arguments else act(given)
                    if not untouched(app.state, before, copies):
                        for sharing in app.apps.values():
                            sharing.check_state()
                    if not isinstance(output, str | dict):
                        raise TypeError(f"it returned {output!r}, neither a text nor an object")
                    text = output if isinstance(output, str) else json.dumps(output, ensure_ascii=False)
                except ToolError as error:
                    output = text = str(error)
                    failed, flagged = True, error.flagged
                    if not untouched(app.state, before, copies):
                        for sharing in app.apps.values() if not error.keeps else ():
                            sharing.state = before
                        for sharing in app.apps.values():
                            sharing.check_state()
            except Exception as error:
                self.failure = self.failure or f"the app {name} failed on {tool}: {type(error).__name__}: {error}"
                text, failed, flagged = "Internal error", True, True
            if not flagged and "outputSchema" in definition:
                structured = {"result": output} if isinstance(output, str) else output
            with (self.folder / name / "calls.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"tool": tool, "arguments": arguments, "result": text, "is_error": failed}) + "\n")
        return {"content": [{"type": "text", "text": text}], **({} if structured is None else {"structuredContent": structured}), "isError": flagged}
