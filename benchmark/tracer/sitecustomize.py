"""Loaded into a plugin's MCP server when make_cases.py traces a call (TASKBENCH_TRACE names the file).

It records, as JSON lines, what the call reads of the plugin's data: each call to a data tool's
implementation or to a plugin function it reaches (TASKBENCH_TRACE_TOOLS names the data tools), with its
arguments and their hash, and each file under the plugin's folder that the call opens, other than code.
When it cannot tell the data tools' functions, it records why."""

import ast
import dataclasses
import enum
import hashlib
import inspect
import json
import numbers
import os
import re
import sys
import textwrap
import threading
import types

TRACE = os.environ.get("TASKBENCH_TRACE")
# The call's workspace, which differs from call to call, written as WORKSPACE.
WORKSPACES = sorted({path for path in [os.environ.get("TASKBENCH_TRACE_WORKSPACE", "")] if path} | {os.path.realpath(path) for path in [os.environ.get("TASKBENCH_TRACE_WORKSPACE", "")] if path}, key=len, reverse=True)
WORKSPACE = "<workspace>"


def plain(value, depth=0):
    """A JSON form of ``value`` that is the same in every process: no memory addresses or workspace."""
    if depth > 50:
        return "..."
    if isinstance(value, enum.Enum):
        return plain(value.value, depth + 1)
    if isinstance(value, os.PathLike):
        value = os.fspath(value)
    if isinstance(value, str):
        for workspace in WORKSPACES:
            value = value.replace(workspace, WORKSPACE)
        return value
    if value is None or isinstance(value, bool | int | float):
        return value
    if isinstance(value, numbers.Number):
        return float(value)
    if isinstance(value, dict):
        return {str(plain(key, depth + 1)): plain(item, depth + 1) for key, item in value.items()}
    if isinstance(value, list | tuple):
        return [plain(item, depth + 1) for item in value]
    if isinstance(value, set | frozenset):
        return sorted((plain(item, depth + 1) for item in value), key=repr)
    if isinstance(value, bytes):
        return hashlib.sha256(value).hexdigest()
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {field.name: plain(getattr(value, field.name), depth + 1) for field in dataclasses.fields(value)}
    if hasattr(value, "model_dump"):
        return plain(value.model_dump(), depth + 1)
    return re.sub(r" at 0x[0-9a-f]+", "", f"{type(value).__qualname__}:{value!r}")


if TRACE:
    root = os.path.realpath(os.getcwd()) + os.sep
    out = open(TRACE, "a", encoding="utf-8")  # noqa: SIM115 - open for the server's life
    seen: set[tuple[str, str]] = set()
    state: dict = {"functions": None}

    def write(record: dict) -> None:
        out.write(json.dumps(record) + "\n")
        out.flush()

    def ours(path: str) -> bool:
        path = os.path.realpath(path)
        return path.startswith(root) and f"{os.sep}.venv{os.sep}" not in path

    def data_functions() -> dict:
        """The code of each data tool's implementation and of every plugin function it calls, transitively."""
        implementations = getattr(sys.modules.get("__main__"), "IMPLEMENTATIONS", None)
        if not isinstance(implementations, dict):
            raise LookupError("the plugin's server has no IMPLEMENTATIONS table")
        by_name = {getattr(tool, "value", tool): function for tool, function in implementations.items()}
        todo = []
        for name in filter(None, os.environ.get("TASKBENCH_TRACE_TOOLS", "").split(",")):
            implementation = by_name.get(name)
            if not isinstance(implementation, types.FunctionType):
                raise LookupError(f"IMPLEMENTATIONS gives no Python function for {name}")
            todo.append(implementation)
        functions = {}
        while todo:
            function = todo.pop()
            if function.__code__ in functions:
                continue
            functions[function.__code__] = function
            names = function.__globals__
            for node in ast.walk(ast.parse(textwrap.dedent(inspect.getsource(function)))):
                if not isinstance(node, ast.Call):
                    continue
                target = None
                if isinstance(node.func, ast.Name):
                    target = names.get(node.func.id)
                elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    target = getattr(names.get(node.func.value.id), node.func.attr, None)
                if isinstance(target, types.FunctionType) and ours(target.__code__.co_filename):
                    todo.append(target)
        return functions

    def profile(frame, event, arg):
        if event != "call":
            return
        code = frame.f_code
        functions = state["functions"]
        if functions is None:
            if code.co_name == "call_tool" and hasattr(sys.modules.get("__main__"), "IMPLEMENTATIONS"):
                try:
                    state["functions"] = data_functions()
                except (LookupError, OSError, TypeError, SyntaxError) as error:
                    state["functions"] = {}
                    write({"untraceable": str(error)})
            return
        if code not in functions:
            return
        count = code.co_argcount + code.co_kwonlyargcount + bool(code.co_flags & inspect.CO_VARARGS) + bool(code.co_flags & inspect.CO_VARKEYWORDS)
        arguments = {name: plain(frame.f_locals.get(name)) for name in code.co_varnames[:count]}
        text = json.dumps(arguments, sort_keys=True)
        key = (f"{os.path.relpath(code.co_filename, root)}:{code.co_qualname}", hashlib.sha256(text.encode()).hexdigest())
        if key not in seen:
            seen.add(key)
            write({"read": key[0], "arguments": key[1], "values": arguments})

    def audit(event, arguments):
        if event == "open" and state["functions"] is not None and isinstance(arguments[0], str | bytes | os.PathLike):
            path = os.fsdecode(arguments[0])
            if ours(path) and not path.endswith((".py", ".pyc")) and os.path.isfile(path):
                key = (f"file {os.path.relpath(os.path.realpath(path), root)}", "")
                if key not in seen:
                    seen.add(key)
                    write({"read": key[0], "arguments": "", "values": None})

    sys.setprofile(profile)
    threading.setprofile(profile)
    sys.addaudithook(audit)
