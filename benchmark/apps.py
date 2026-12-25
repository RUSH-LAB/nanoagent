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
"""

import importlib.util
import inspect
import json
import re
import socketserver
import sys
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Any

import plugins

# The MCP protocol versions with this handshake (modelcontextprotocol.io/specification/versioning), newest first.
PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
# JSON Schema's types, as Python reads them from JSON.
TYPES = {"string": str, "boolean": bool, "integer": int, "number": (int, float), "array": list, "object": dict, "null": type(None)}
# The JSON Schema keywords problem() checks, and those that only describe.
CHECKED = {"type", "enum", "anyOf", "properties", "required", "additionalProperties", "items", "$ref", "$defs", "format"}
DESCRIBES = {"description", "title", "default", "examples", "deprecated", "readOnly", "x-google-enum-descriptions"}
# The formats that bound an integer, by their bits; any other format (date-time, byte) only describes a text, which the
# app reads.
INTEGERS = {"int32": 32, "int64": 64}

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
    """A tool's failure, in the words the real connector answers with."""


class App:
    """An app's data and its tools. A tool is the method of its name (any character but a letter, digit or _ as _),
    called with the arguments the agent gave, checked against the tool's input schema, and the schema's defaults for
    the others. It returns the text, or the JSON object, the real tool returns, raises :class:`ToolError` when it
    fails, and changes ``state`` in place. Any other exception is a bug in the app and fails the run."""

    # Its connector.json, as :func:`load` fills it.
    connector: dict[str, Any]

    def __init__(self, state: dict[str, Any], today: date) -> None:
        # The case's data file, as JSON. What the calls leave of it is the run's state.json.
        self.state = state
        # The run's date, the only clock an app has.
        self.today = today
        self._count = 0

    def check(self) -> None:
        """A ValueError when ``state`` is not whole and consistent: before the run, and after every call."""
        raise NotImplementedError

    def count(self) -> int:
        """1, 2, ... in the order asked for: what the ids of new things are made from."""
        self._count += 1
        return self._count


def problem(schema: dict[str, Any], value: Any, name: str, defs: dict[str, Any]) -> str | None:
    """What is wrong with ``value`` by ``schema``, or None. ``defs`` is the tool's schema's $defs, which $ref names."""
    if "$ref" in schema and (found := problem(defs[schema["$ref"].removeprefix("#/$defs/")], value, name, defs)):
        return found
    if "anyOf" in schema and all(problem(option, value, name, defs) for option in schema["anyOf"]):
        return f"{name}: {json.dumps(value)} matches none of the forms it may take"
    if "type" in schema and (not isinstance(value, TYPES[schema["type"]]) or isinstance(value, bool) and schema["type"] != "boolean"):
        return f"{name}: must be of type {schema['type']}, not {json.dumps(value)}"
    if "enum" in schema and value not in schema["enum"]:
        return f"{name}: must be one of {json.dumps(schema['enum'])}, not {json.dumps(value)}"
    if schema.get("format") in INTEGERS and isinstance(value, int) and not -(limit := 2 ** (INTEGERS[schema["format"]] - 1)) <= value < limit:
        return f"{name}: {value} is out of range for {schema['format']}"
    if isinstance(value, list) and "items" in schema:
        return next(filter(None, (problem(schema["items"], item, f"{name}[{index}]", defs) for index, item in enumerate(value))), None)
    if isinstance(value, dict):
        known, extra = schema.get("properties", {}), schema.get("additionalProperties", True)
        for key in schema.get("required", []):
            if key not in value:
                return f"{name}: {key} is required"
        for key, item in value.items():
            if key not in known and extra is False:
                return f"{name}: there is no {key}; it takes {', '.join(known) or 'nothing'}"
            if found := problem(known.get(key, extra if isinstance(extra, dict) else {}), item, key, defs):
                return found
    return None


def unchecked(schema: dict[str, Any]) -> set[str]:
    """The keywords of ``schema`` that problem() would pass over."""
    inner = [*schema.get("properties", {}).values(), *schema.get("$defs", {}).values(), *schema.get("anyOf", []), *(value for key in ("items", "additionalProperties") if isinstance(value := schema.get(key), dict))]
    return set(schema) - CHECKED - DESCRIBES | {keyword for part in inner for keyword in unchecked(part)}


def method(tool: str) -> str:
    return re.sub(r"\W", "_", tool)


def load(name: str, data: dict[str, Any], today: date) -> App:
    """The app apps/<name>/ holding ``data``, for a run on ``today``: a ValueError when its data is not consistent, or
    when its methods are not its connector's tools."""
    folder = plugins.APPS / name
    spec = importlib.util.spec_from_file_location(f"app_{method(name)}", folder / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    [cls] = [value for value in vars(module).values() if isinstance(value, type) and issubclass(value, App) and value.__module__ == spec.name]
    app = cls(data, today)
    app.check()
    app.connector = connector(folder, data)
    for tool in app.connector["tools"]:
        if keywords := unchecked(tool["inputSchema"]):
            raise ValueError(f"{name}'s {tool['name']} has JSON Schema keywords apps.problem does not check: {sorted(keywords)}")
        if not hasattr(cls, method(tool["name"])) or hasattr(App, method(tool["name"])):
            raise ValueError(f"{name}'s app.py has no method {method(tool['name'])} of its own for its tool {tool['name']}")
        inspect.signature(getattr(app, method(tool["name"]))).bind(**tool["inputSchema"].get("properties", {}))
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
                listening.append(server := socketserver.ThreadingUnixStreamServer(str(sockets / f"{name}.sock"), self.handler(name)))
                server.daemon_threads = True
                threading.Thread(target=server.serve_forever, daemon=True).start()
                servers[name] = {"command": sys.executable, "args": ["-I", "-c", RELAY, server.server_address]}
            yield servers
        finally:
            for server in listening:
                server.shutdown()
                server.server_close()
            with self.lock:
                for name, app in self.apps.items():
                    (self.folder / name / "state.json").write_text(json.dumps(app.state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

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
            result = self.call(name, params.get("name"), params.get("arguments", {}))
        else:
            return {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": f"Method not found: {message['method']}"}}
        return {"jsonrpc": "2.0", "id": message["id"], "result": result}

    def call(self, name: str, tool: Any, arguments: Any) -> dict[str, Any]:
        """One tool call, made and logged: MCP's result, an object also as structuredContent, and a text so when the
        tool declares an output schema, as FastMCP wraps it."""
        with self.lock:
            app = self.apps[name]
            definition = next((known for known in app.connector["tools"] if known["name"] == tool), None)
            structured, failed = None, False
            try:
                if definition is None:
                    raise ToolError(f"Unknown tool: {tool!r}")
                if found := problem(definition["inputSchema"], arguments, "arguments", definition["inputSchema"].get("$defs", {})):
                    raise ToolError(f"Invalid arguments for tool {tool}: {found}")
                defaults = {key: value["default"] for key, value in definition["inputSchema"].get("properties", {}).items() if "default" in value}
                output = getattr(app, method(tool))(**defaults | arguments)
                app.check()
                text = output if isinstance(output, str) else json.dumps(output, ensure_ascii=False)
                if "outputSchema" in definition:
                    structured = {"result": output} if isinstance(output, str) else output
            except ToolError as error:
                text, failed = str(error), True
            except Exception as error:
                self.failure = self.failure or f"the app {name} failed on {tool}: {type(error).__name__}: {error}"
                text, failed = "Internal error", True
            with (self.folder / name / "calls.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"tool": tool, "arguments": arguments, "result": text, "is_error": failed}, ensure_ascii=False) + "\n")
        return {"content": [{"type": "text", "text": text}], **({} if structured is None else {"structuredContent": structured}), "isError": failed}
