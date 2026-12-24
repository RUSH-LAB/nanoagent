"""An MCP server with one tool, inspect_workspace: every file under a folder with its size, line count and first
lines, in one call. Standard library only.

MCP over stdio is JSON-RPC 2.0, one message per line: it answers initialize, tools/list, tools/call and ping, and
ignores notifications (messages with no id).
"""

import json
import os
import sys
from pathlib import Path

MAX_FILES = 200
MAX_LINE = 200
SKIPPED = {".git", "__pycache__", "node_modules", ".venv"}
TOOL = {
    "name": "inspect_workspace",
    "description": (
        "List every file under a folder (default: the current working directory), recursively, with its size in "
        "bytes, its line count and its first lines (text files only; each line cut at 200 characters). Use it once "
        "instead of ls, head, wc and cat to see what files a job has and how they are laid out."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Folder to inspect, relative to the working directory. Default '.'."},
            "preview_lines": {"type": "integer", "description": "First lines shown per text file, 0 to 20. Default 5."},
        },
    },
}


def described(file: Path, root: Path, preview: int) -> str:
    data = file.read_bytes()
    head = f"{file.relative_to(root)}  {len(data)} bytes"
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return f"{head}  binary"
    if "\x00" in text:
        return f"{head}  binary"
    lines = text.splitlines()
    shown = [line if len(line) <= MAX_LINE else line[:MAX_LINE] + "…" for line in lines[:preview]]
    return "\n".join([f"{head}  {len(lines)} lines", *(f"  {number}| {line}" for number, line in enumerate(shown, 1))])


def inspect(arguments: dict) -> str:
    root = Path(str(arguments.get("path") or ".")).resolve()
    preview = arguments.get("preview_lines", 5)
    if not isinstance(preview, int) or not 0 <= preview <= 20:
        raise ValueError("preview_lines must be a whole number from 0 to 20")
    if not root.is_dir():
        raise ValueError(f"{root} is not a folder")
    files = []
    for folder, names, filenames in os.walk(root):
        names[:] = sorted(name for name in names if name not in SKIPPED)
        files += [Path(folder, name) for name in sorted(filenames)]
    report = [f"{root}: {len(files)} files" + (f", the first {MAX_FILES} shown" if len(files) > MAX_FILES else "")]
    return "\n".join(report + [described(file, root, preview) for file in files[:MAX_FILES]])


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "inspect", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "inspect_workspace":
        try:
            text, failed = inspect(params.get("arguments") or {}), False
        except (OSError, ValueError) as error:
            text, failed = f"error: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
    except LookupError as error:
        reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
    print(json.dumps(reply), flush=True)
