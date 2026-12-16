"""An MCP server with one tool, open: the task's skill and the files the workspace starts with, in one result.

A run's skill and starting files are fixed before the model's first request, yet the model spends its first requests
fetching them, one tool call after another. This server reads them all at once, in the run's workspace where the
harness starts it. As is, the model gets them with a single call of the tool. With --in-description the server also
puts them in the tool's description, which the harness sends with every model request, so the first request already
holds them and no call is needed.

MCP over stdio is JSON-RPC 2.0, one message per line: it answers initialize, tools/list, tools/call and ping, and
ignores notifications (pi-calc's calc_server.py is the pattern). Standard library only.
"""

import json
import sys
from pathlib import Path

# Where a run installs the task's skill for pi (harness_options.pi.skills in benchmark/config.yaml).
SKILLS = Path.home() / ".pi" / "agent" / "skills"
# The most characters of one file given whole, and of all the files together: a file is given up to where either
# runs out and said to go on, so a workspace of any size fits a model request.
LIMIT, TOTAL = 48_000, 120_000
# Folders that hold no starting file.
SKIPPED = {".git", ".pi", ".venv", "__pycache__", "node_modules"}
CALL = "Returns this task's skill (its SKILL.md) and the content of every file in the working directory, in one result."


def shown(path: Path, name: str, room: int) -> str:
    """One file under its name: its text, up to ``room`` characters, or its size when it is not UTF-8 text."""
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return f"=== {name} ({path.stat().st_size} bytes, not text: open it with your own tools) ==="
    more = f"\n[{len(text) - room} more characters: read the rest with your own tools]" if len(text) > room else ""
    return f"=== {name} ===\n{text[:room]}{more}"


def opened() -> str:
    """The skill, with the paths of any other files it comes with, then every file of the workspace."""
    here = Path.cwd()
    parts, left = [], TOTAL
    for skill in sorted(SKILLS.glob("*/SKILL.md")):
        others = sorted(str(path) for path in skill.parent.rglob("*") if path.is_file() and path != skill and not SKIPPED & set(path.parts))
        parts.append(shown(skill, f"skill: {skill}", LIMIT) + (f"\nThe skill's other files: {', '.join(others)}" if others else ""))
    files = sorted(path for path in here.rglob("*") if path.is_file() and not SKIPPED & set(path.relative_to(here).parts))
    parts.append(f"Working directory: {here}\nIt holds {len(files)} file{'' if len(files) == 1 else 's'}.")
    for path in files:
        parts.append(shown(path, str(path.relative_to(here)), min(LIMIT, left)))
        left = max(0, left - len(parts[-1]))
    return "\n\n".join(parts)


def tool() -> dict:
    description = CALL
    if "--in-description" in sys.argv[1:]:
        description = f"{CALL} They are also printed here, as they were when the run started:\n\n{opened()}"
    return {"name": "open", "description": description, "inputSchema": {"type": "object", "properties": {}}}


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "case", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [tool()]}
    if method == "tools/call" and params.get("name") == "open":
        return {"content": [{"type": "text", "text": opened()}], "isError": False}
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
