"""An MCP server with one tool, briefing: the workspace's files and the contents of the small ones, in one reply of at
most LIMIT bytes. Read-only. Standard library only.

MCP over stdio is JSON-RPC 2.0, one message per line: the harness starts this program in the workspace and writes
requests to its stdin, and it answers each on stdout. It answers initialize, tools/list, tools/call and ping, and
ignores notifications (messages with no id).

The reply gives every file, in the order of their paths, as "=== <path> (<size>) ===" and below it the file's whole
text, or a SQLite database's schema. Nothing is cut: what is not given whole says "omitted" and why. When not everything
fits, the smallest files go first; when not even the lines naming the files fit, the reply is a list of files only.
"""

import json
import os
import sqlite3
import stat
import sys
from bisect import bisect_right
from collections.abc import Iterator
from contextlib import closing
from itertools import accumulate
from pathlib import Path

LIMIT = 8192  # of the whole reply, in bytes of UTF-8
TOOL = {
    "name": "briefing",
    "description": (
        "Read-only overview of the workspace in one call: every file with its size, the full text of small text files and "
        f"the schemas (no rows) of SQLite databases, up to {LIMIT:,} bytes in all. Files left out are marked omitted; read "
        "them with your other tools."
    ),
    "inputSchema": {"type": "object", "properties": {}},
}


def files(folder: Path) -> Iterator[Path]:
    """Everything below ``folder`` but the folders it looks into: a symbolic link is not followed, and a folder that
    cannot be opened is given itself."""
    try:
        inside = list(os.scandir(folder))
    except OSError:
        yield folder
        return
    for entry in inside:
        if entry.is_dir(follow_symlinks=False):
            yield from files(Path(entry.path))
        else:
            yield Path(entry.path)


def schema(database: Path) -> str:
    """The database's CREATE statements. Opened immutable, SQLite takes no lock and writes no file."""
    with closing(sqlite3.connect(f"{database.as_uri()}?mode=ro&immutable=1", uri=True)) as connection:
        return "".join(f"{sql};\n" for (sql,) in connection.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY rowid"))


def described(path: Path) -> tuple[str, str | None]:
    """What the reply says of a file in parentheses, and the text it may give: None for a file it cannot give."""
    status = path.lstat()
    if not stat.S_ISREG(status.st_mode):
        kind = "a symbolic link, not followed" if path.is_symlink() else "a folder that cannot be opened" if path.is_dir() else "not a regular file"
        return f"omitted: {kind}", None
    size = f"{status.st_size} bytes"
    try:
        with path.open("rb") as file:
            data = file.read(LIMIT + 1)
        if data.startswith(b"SQLite format 3\0"):
            if any(path.with_name(path.name + suffix).exists() for suffix in ("-wal", "-journal")):
                return f"{size}, SQLite, omitted: changes wait in its journal", None
            return f"{size}, SQLite, schema only", schema(path)
        if len(data) > LIMIT:
            return f"{size}, omitted: does not fit", None
        if b"\0" not in data:
            return size, data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    except (OSError, sqlite3.Error) as error:
        return f"{size}, omitted: {error.strerror if isinstance(error, OSError) else error}", None
    return f"{size}, omitted: not UTF-8 text", None


def length(text: str) -> int:
    return len(text.encode("utf-8"))


def briefing(workspace: Path) -> str:
    paths = sorted(files(workspace))
    title = f"Files in the workspace: {len(paths)}\n"
    # A name with a line break, or with bytes that are no text, is written as Python writes it.
    names = [name if (name := str(path.relative_to(workspace))).isprintable() else ascii(name) for path in paths]
    lines = [f"{name} ({path.lstat().st_size} bytes)\n" for name, path in zip(names, paths, strict=True)]
    if length("".join(lines)) <= LIMIT:
        blocks, whole = [], {}
        for index, (name, path) in enumerate(zip(names, paths, strict=True)):
            facts, text = described(path)
            if text is not None:
                whole[index] = f"=== {name} ({facts}) ===\n{text}\n"
                facts += ", omitted: does not fit"
            blocks.append(f"=== {name} ({facts}) ===\n")
        room = LIMIT - length(title + "".join(blocks))
        for index in sorted(whole, key=lambda index: (length(whole[index]), index)):
            more = length(whole[index]) - length(blocks[index])
            if more <= room:
                blocks[index] = whole[index]
                room -= more
        if room >= 0:
            return title + "".join(blocks)
    title += "Contents omitted: too many files.\n"
    rest = "... and {} more files, not listed\n"
    kept = bisect_right(list(accumulate(map(length, lines))), LIMIT - length(title + rest.format(len(lines))))
    return title + "".join(lines[:kept]) + (rest.format(len(lines) - kept) if kept < len(lines) else "")


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "workspace", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "briefing":
        try:
            text, failed = briefing(Path.cwd()), False
        except OSError as error:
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
