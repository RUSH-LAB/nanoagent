"""toolcache v4: one MCP tool, read, that returns every file the agent asks for in one call, and answers a file it
already returned, unchanged, with a one-line note. Standard library only.

Why. Every model call sends the system prompt, the tool definitions and the whole conversation again, so a run's input
tokens grow with its turns. In pi's runs with DeepSeek about half of a run's input is that fixed setup, sent again on
each of about four calls, and two of the three tool turns only read: one the skill, one the input files. Versions 1 to
3 cached two tools, read and run, with a Bloom filter of writes and SimHash near-repeat logging; on these tasks they
answered no call from the cache, since agents almost never repeat a call, and their longer tool definitions and
instructions cost tokens on every call. This version keeps one tool, with a short definition, made to read everything
in one turn, and keeps the cache where a batch read makes it useful: a file read again comes back as a note.

read(paths). Each path is a file, a directory or a glob, relative to the workspace or absolute. A directory stands for
every regular file under it, hidden ones included, in sorted order, at most DIR_FILES of them (with a note of how many
more there are), so the agent sees every file a task gives it. Each file comes back as "==> path <==" and its text: at
most FILE_LINES lines when it was named, DIR_FILE_LINES when it was found under a directory, with a note of how many
lines were left out. A binary file comes back as its size. An answer stops short of MAX_OUTPUT characters, naming how
many files it left for another call.

Cache. For each file it returned in full the server keeps the SHA-256 of its bytes. A later read of the same file (the
same resolved path) whose bytes have the same SHA-256 answers "[cached] unchanged since your earlier read" instead of
the text. The hash is taken of the file as it is at the time of the later read, so the note is given only when the
text would be the same: no change can make it stale. A file returned in part is never answered this way.

Blocks. Files in one folder often share boilerplate (calendar exports repeat the same header and time-zone block), and
a file read again after a change is mostly what was shown before. Every window of BLOCK lines the server has shown as
text is kept in a dict from the window's 64-bit fingerprint to where it was shown. When a file holds a window with a
known fingerprint whose lines equal the earlier ones exactly (checked, so a fingerprint collision cannot hide a line),
the run of lines it shares with the earlier text, extended only over lines shown as text, is replaced by one line
saying where they were shown. So a pointer leads only to text the agent was given, never to another pointer.

Log. Every call's counts (paths asked, files returned, files answered from the cache, blocks pointed to, files left
out, characters returned and saved) are kept in memory and written to .toolcache_log.jsonl in the workspace when the
client closes the server, so the log is not something the agent can read while it works.

MCP over stdio is JSON-RPC 2.0, one message per line; the server answers initialize, tools/list, tools/call and ping,
and ignores notifications.
"""

import glob
import hashlib
import json
import os
import signal
import sys
import time

ROOT = os.getcwd()
LOG = os.path.join(ROOT, ".toolcache_log.jsonl")
MAX_OUTPUT = 60_000  # characters in one answer
FILE_LINES = 2_000  # lines of a file named in paths
DIR_FILE_LINES = 300  # lines of each file found under a directory
DIR_FILES = 100  # files read from one directory
BLOCK = 8  # lines in a window a later file can point back to
CACHED = "[cached] unchanged since your earlier read\n"
TOOLS = [
    {
        "name": "read",
        "description": (
            "Read text files in one call: list every path you need, files or directories (a directory reads all its "
            "files). A file you already read that has not changed comes back as a short [cached] note."
        ),
        "inputSchema": {"type": "object", "properties": {"paths": {"type": "array", "items": {"type": "string"}}}, "required": ["paths"]},
    },
]


def fingerprint(lines):
    return hashlib.blake2b("".join(lines).encode("utf-8", "surrogateescape"), digest_size=8).digest()


class Cache:
    def __init__(self):
        self.files = {}  # resolved path -> SHA-256 of the bytes returned in full
        self.shown = {}  # resolved path -> the lines last returned of it, for checking a block against them
        self.literal = {}  # resolved path -> for each of those lines, whether it was shown as text (not pointed to)
        self.windows = {}  # fingerprint of BLOCK lines shown as text -> (resolved path, index of its first line)
        self.calls = []

    def files_of(self, path):
        """The regular files a path stands for (a file, a folder's files, or a glob's matches) and a note, if any."""
        resolved = os.path.normpath(os.path.join(ROOT, os.path.expanduser(path)))
        if os.path.isfile(resolved):
            return [(resolved, True)], None
        if not os.path.isdir(resolved):
            matches = sorted(name for name in glob.glob(resolved) if os.path.isfile(name)) if glob.has_magic(path) else []
            return ([(name, True) for name in matches[:DIR_FILES]], None) if matches else ([], f"error: no such file or folder: {path}")
        found = []
        for folder, subfolders, names in os.walk(resolved):
            subfolders.sort()
            found += [os.path.join(folder, name) for name in sorted(names) if os.path.join(folder, name) != LOG]
        found = [name for name in found if os.path.isfile(name)]
        more = len(found) - DIR_FILES
        note = f"[{more} more {'file' if more == 1 else 'files'} under {path} left out]" if more > 0 else None
        return [(name, False) for name in found[:DIR_FILES]], note

    def shown_name(self, resolved):
        inside = resolved == ROOT or resolved.startswith(ROOT + os.sep)
        return os.path.relpath(resolved, ROOT) if inside else resolved

    def render(self, resolved, named):
        """The file's text as it would be returned (a note when cached, else its lines with blocks shown before pointed
        to), its counts, and the update to make to the cache once the text is sent."""
        counts = {"cached": 0, "blocks": 0, "truncated": 0, "saved": 0}
        with open(resolved, "rb") as handle:
            data = handle.read()
        digest = hashlib.sha256(data).hexdigest()
        if self.files.get(resolved) == digest:
            counts["cached"] = 1
            counts["saved"] = sum(len(line) for line in self.shown.get(resolved, []))
            return CACHED, counts, lambda: None
        if b"\0" in data[:8192]:
            return f"[binary file, {len(data)} bytes]", counts, lambda: self.files.pop(resolved, None)
        lines = data.decode("utf-8", "replace").splitlines(keepends=True)
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        limit = FILE_LINES if named else DIR_FILE_LINES
        kept, cut = lines[:limit], len(lines) - limit
        out, literal, i = [], [], 0
        while i < len(kept):
            match = self.windows.get(fingerprint(kept[i:i + BLOCK])) if BLOCK and i + BLOCK <= len(kept) else None
            if match is not None:
                source, start = match
                earlier, shown = self.shown[source], self.literal[source]
                # Checked line by line, so a fingerprint collision can never hide a line, and extended only over lines
                # the earlier answer showed as text, so a pointer never leads to another pointer.
                if earlier[start:start + BLOCK] == kept[i:i + BLOCK] and all(shown[start:start + BLOCK]):
                    length = BLOCK
                    while i + length < len(kept) and start + length < len(earlier) and shown[start + length] and kept[i + length] == earlier[start + length]:
                        length += 1
                    where = "your earlier read of this file" if source == resolved else self.shown_name(source)
                    out.append(f"[lines {i + 1}-{i + length} are lines {start + 1}-{start + length} of {where}]\n")
                    counts["blocks"] += 1
                    counts["saved"] += sum(len(line) for line in kept[i:i + length]) - len(out[-1])
                    literal += [False] * length
                    i += length
                    continue
            out.append(kept[i])
            literal.append(True)
            i += 1
        if cut > 0:
            out.append(f"[{cut} more lines left out: read this file alone, or use bash, for the rest]\n")
            counts["truncated"] = 1

        def commit():
            # Only windows the agent was shown as text can be pointed to later, and a cut file is never cached.
            for index in range(len(kept) - BLOCK + 1 if BLOCK else 0):
                if all(literal[index:index + BLOCK]):
                    self.windows.setdefault(fingerprint(kept[index:index + BLOCK]), (resolved, index))
            # Windows that pointed into this file's earlier text are checked against its new text before any use.
            self.shown[resolved], self.literal[resolved] = kept, literal
            if cut > 0:
                self.files.pop(resolved, None)
            else:
                self.files[resolved] = digest

        return "".join(out) or "(empty file)\n", counts, commit

    def call(self, arguments):
        started = time.monotonic()
        paths = arguments.get("paths")
        if isinstance(paths, str):
            # A list some models send as its JSON text, or one path.
            try:
                paths = json.loads(paths) if paths.lstrip().startswith("[") else [paths]
            except json.JSONDecodeError:
                paths = [paths]
        if not isinstance(paths, list) or not paths or not all(isinstance(path, str) and path for path in paths):
            raise ValueError("paths must be a list of file or folder paths")
        totals = {"files": 0, "cached": 0, "blocks": 0, "truncated": 0, "errors": 0, "left": 0, "saved": 0}
        parts, seen, size = [], set(), 0
        for path in paths:
            found, note = self.files_of(path)
            for resolved, named in found:
                if resolved in seen:
                    continue
                seen.add(resolved)
                try:
                    body, counts, commit = self.render(resolved, named)
                except OSError as error:
                    body, counts, commit = f"error: {error.strerror or error}\n", {"errors": 1}, lambda: None
                part = f"==> {self.shown_name(resolved)} <==\n{body}"
                if size + len(part) > MAX_OUTPUT:
                    totals["left"] += 1
                    continue
                commit()
                parts.append(part)
                size += len(part)
                totals["files"] += 1
                for key, value in counts.items():
                    totals[key] += value
            if note is not None:
                totals["errors"] += note.startswith("error")
                parts.append(note + "\n")
        if totals["left"]:
            left = totals["left"]
            parts.append(f"[{left} more {'file' if left == 1 else 'files'} not shown, to keep this answer short: read {'it' if left == 1 else 'them'} in another call]\n")
        text = "".join(parts).rstrip("\n")
        self.calls.append({"call": len(self.calls) + 1, "paths": len(paths), **totals, "chars": len(text), "ms": round(1000 * (time.monotonic() - started))})
        return text, totals["files"] == 0


CACHE = None


def write_log(*_):
    """Write every call's counts to the workspace, once, when the client closes the server."""
    global CACHE
    cache, CACHE = CACHE, None
    if cache is None:
        return
    try:
        with open(LOG, "w", encoding="utf-8") as handle:
            for record in cache.calls:
                handle.write(json.dumps(record) + "\n")
    except OSError:
        pass


def shutdown(*_):
    write_log()
    sys.exit(0)


def answer(request):
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "toolcache", "version": "4.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call" and params.get("name") == "read":
        try:
            text, failed = CACHE.call(params.get("arguments") or {})
        except Exception as error:  # a bad argument, or anything else: an error answer, never a dead server
            text, failed = f"error: {type(error).__name__}: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


def main():
    global CACHE
    CACHE = Cache()
    signal.signal(signal.SIGTERM, shutdown)
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(request, dict) or "id" not in request:
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply), flush=True)
    write_log()


if __name__ == "__main__":
    main()
