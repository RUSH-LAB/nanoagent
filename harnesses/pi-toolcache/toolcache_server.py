"""toolcache: an MCP server that skips repeated tool calls soundly. Standard library only.

Two tools, read (a file) and run (a shell command that only reads or computes), each answering in full the first
time. A later call with the same arguments answers "[cached]" and the earlier call's number instead, when nothing it
depends on has changed since: a read depends on its file, a run on every file under the workspace.

Invalidation. Before every call the server takes a snapshot of the workspace, each regular file's (size, mtime_ns,
inode), and compares it with the last one; for every file whose entry differs, appeared or vanished it inserts
(path, epoch) into a Bloom filter of writes (2048 bits, 4 hashes) and starts a new epoch. A read entry is valid while
its path was not written in any epoch since it was made, which the Bloom filter answers with no false negatives: a
false positive only costs a miss. Files that change within one mtime tick at an unchanged size are caught by also
hashing every file a read entry depends on before answering from the cache. A run entry is valid only while no file
at all changed since (epoch unchanged). So a cached answer is always one a fresh call would give, as long as the
command is deterministic in the workspace's files, which the system prompt asks the model to keep to.

MCP over stdio is JSON-RPC 2.0, one message per line; the server answers initialize, tools/list, tools/call and
ping, and ignores notifications. Every call is logged, with whether it hit, to toolcache_log.jsonl in the run's temp
folder, for the report's analysis.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.getcwd()
MAX_OUTPUT = 60_000
TIMEOUT = 120
LOG = os.path.join(tempfile.gettempdir(), "toolcache_log.jsonl")
TOOLS = [
    {
        "name": "read",
        "description": (
            "Read a text file (path relative to the workspace or absolute), optionally from line `offset` (1-based) for "
            "`limit` lines. A repeat of an earlier read whose file is unchanged answers [cached] with the earlier call's "
            "number: its output is still exact."
        ),
        "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}, "offset": {"type": "integer"}, "limit": {"type": "integer"}}, "required": ["path"]},
    },
    {
        "name": "run",
        "description": (
            "Run a shell command that only reads files or computes (no writes, no network, no clock or randomness) in the "
            "workspace, and answer its exit code and output. A repeat of an earlier identical command, with no file in "
            "the workspace changed since, answers [cached] with the earlier call's number: its output is still exact. "
            "Pass fresh: true to run it again anyway."
        ),
        "inputSchema": {"type": "object", "properties": {"command": {"type": "string"}, "fresh": {"type": "boolean"}}, "required": ["command"]},
    },
]


class Bloom:
    """A Bloom filter of strings: no false negatives."""

    def __init__(self, bits=2048, hashes=4):
        self.bits, self.hashes, self.array = bits, hashes, bytearray(bits // 8)

    def _positions(self, item):
        digest = hashlib.sha256(item.encode()).digest()
        return [int.from_bytes(digest[4 * i:4 * i + 4], "big") % self.bits for i in range(self.hashes)]

    def add(self, item):
        for bit in self._positions(item):
            self.array[bit // 8] |= 1 << (bit % 8)

    def __contains__(self, item):
        return all(self.array[bit // 8] >> (bit % 8) & 1 for bit in self._positions(item))


def snapshot():
    found = {}
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", ".venv")]
        for name in files:
            path = os.path.join(folder, name)
            try:
                info = os.stat(path, follow_symlinks=False)
            except OSError:
                continue
            found[os.path.relpath(path, ROOT)] = (info.st_size, info.st_mtime_ns, info.st_ino)
    return found


def digest(path):
    try:
        with open(path, "rb") as handle:
            return hashlib.sha256(handle.read()).hexdigest()
    except OSError:
        return None


class Cache:
    def __init__(self):
        self.epoch, self.seen, self.writes = 0, snapshot(), Bloom()
        self.entries, self.calls = {}, 0

    def observe(self):
        """Record every file changed since the last call as written in a new epoch."""
        now = snapshot()
        changed = [path for path in now.keys() | self.seen.keys() if now.get(path) != self.seen.get(path)]
        if changed:
            self.epoch += 1
            for path in changed:
                self.writes.add(f"{path}@{self.epoch}")
        self.seen = now

    def written_since(self, path, epoch):
        return any(f"{path}@{later}" in self.writes for later in range(epoch + 1, self.epoch + 1))

    def call(self, name, arguments):
        self.calls += 1
        self.observe()
        number, started = self.calls, time.monotonic()
        if name == "read":
            path = os.path.normpath(os.path.join(ROOT, str(arguments["path"])))
            key = json.dumps(["read", path, arguments.get("offset"), arguments.get("limit")])
            entry = self.entries.get(key)
            relative = os.path.relpath(path, ROOT)
            if entry and not self.written_since(relative, entry["epoch"]) and digest(path) == entry["sha"]:
                return self.hit(number, name, entry, started)
            text, failed = read_file(path, arguments.get("offset"), arguments.get("limit"))
            self.entries[key] = {"call": number, "epoch": self.epoch, "sha": digest(path), "size": len(text)}
        else:
            command = str(arguments["command"])
            key = json.dumps(["run", command])
            entry = self.entries.get(key)
            if entry and not arguments.get("fresh") and entry["epoch"] == self.epoch:
                return self.hit(number, name, entry, started)
            before = self.epoch
            text, failed = run_command(command)
            self.observe()  # files the command wrote invalidate every entry that depends on them
            if self.epoch == before:
                self.entries[key] = {"call": number, "epoch": self.epoch, "size": len(text)}
            else:
                self.entries.pop(key, None)  # a command that writes is never answered from the cache
        log({"call": number, "tool": name, "hit": False, "chars": len(text), "seconds": round(time.monotonic() - started, 3)})
        return text, failed

    def hit(self, number, name, entry, started):
        log({"call": number, "tool": name, "hit": True, "of": entry["call"], "chars_saved": entry["size"], "seconds": round(time.monotonic() - started, 3)})
        return f"[cached] Unchanged: same result as toolcache call {entry['call']} above.", False


def read_file(path, offset, limit):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines(keepends=True)
    except OSError as error:
        return f"error: {error}", True
    start = max(int(offset or 1), 1) - 1
    chosen = lines[start:start + int(limit)] if limit else lines[start:]
    text = "".join(chosen)
    return (text[:MAX_OUTPUT] + "\n[output cut]" if len(text) > MAX_OUTPUT else text), False


def run_command(command):
    try:
        done = subprocess.run(["bash", "-c", command], cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT, errors="replace")
    except subprocess.TimeoutExpired:
        return f"error: timed out after {TIMEOUT} s", True
    text = f"exit code {done.returncode}\n{done.stdout}{done.stderr}"
    return (text[:MAX_OUTPUT] + "\n[output cut]" if len(text) > MAX_OUTPUT else text), done.returncode != 0


def log(record):
    try:
        with open(LOG, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
    except OSError:
        pass


CACHE = Cache()


def answer(request):
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "toolcache", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call" and params.get("name") in ("read", "run"):
        arguments = params.get("arguments") or {}
        try:
            text, failed = CACHE.call(params["name"], arguments)
        except (KeyError, TypeError, ValueError) as error:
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
