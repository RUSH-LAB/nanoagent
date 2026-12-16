"""toolcache: an MCP server that skips repeated tool calls soundly. Standard library only.

Two tools, read (a file) and run (a shell command that only reads or computes), each answering in full the first
time. A later call that repeats an earlier one answers "[cached]" and the earlier call's number instead, when nothing
it depends on has changed since: a read depends on its file, a run on every file under the workspace.

Repeats. A call repeats an earlier one when their keys are equal, exactly (the same arguments) or after a
normalization that never changes what the call does: a read's path resolved against the workspace and its default
offset and limit made explicit; a run's command with each run of unquoted spaces and tabs made one space and each line
trimmed (left as it is when it holds a comment, a backquote, a here-document, a $'...' string or a ${...} expansion,
where spacing can be data). A near repeat, a call whose 64-bit SimHash over its tokens and character trigrams is within
NEAR_BITS bits of an earlier call's, is found by locality-sensitive hashing (21 bands of 3 bits: any pair within 20 bits
shares a band) and only logged with whether its output equals the earlier one's: it is never answered from the cache,
since a near repeat's output can differ, and the log measures how often it does.

Invalidation. Before every call the server takes a snapshot of the workspace, each regular file's (size, mtime_ns,
inode), and compares it with the last one; for every file whose entry differs, appeared or vanished it inserts
(path, epoch) into a Bloom filter of writes (2048 bits, 4 hashes) and starts a new epoch. A read entry is valid while
its path was not written in any epoch since it was made, which the Bloom filter answers with no false negatives (a
false positive only costs a miss), and while the file's SHA-256 still matches, which also catches a change within one
mtime tick at an unchanged size. A run entry is valid only while no file at all changed since (epoch unchanged), and a
command that changed files is never answered from the cache. So a cached answer is one a fresh call would give, as long
as the command is deterministic in the workspace's files, which the system prompt asks the model to keep to.

Audit. Right after answering from the cache, the server runs the call again, unless a file changed meanwhile, and
compares the output's SHA-256 with the cached one's: a difference is a false serve. The agent never sees the audit.

Commands. A command runs under bash in the workspace with no stdin and in a process group of its own. The server's
stdin is the client's JSON-RPC stream, so a command reading stdin (cat or grep with no file, a script calling input())
would otherwise swallow the client's next requests, and a pipeline left running after a timeout would go on swallowing
them, so that every later call goes unanswered. pi's MCP client (pi-mcp) gives each request 30 s, and the server answers
one request at a time: a command is stopped, with its whole process group, after TIMEOUT seconds and an audit's rerun
after AUDIT_TIMEOUT, so a call is answered before the client gives up even when an audit runs just before it. A command
that was stopped is never answered from the cache, and neither is one that wrote files.

Log. Every call is kept in memory: its tool, its bucket (first, exact, normalized, near), the earlier call it repeats
or is near to and at how many bits, whether it was answered from the cache, whether its output equals the earlier
call's, the audit's result, and its sizes and times (no arguments, no outputs). When the client closes the server
(stdin ends, or SIGTERM), it writes them to .toolcache_log.jsonl in the workspace, which the run keeps. Writing only
at the end keeps the log out of what the agent can observe, so it cannot make a cached answer stale.

MCP over stdio is JSON-RPC 2.0, one message per line; the server answers initialize, tools/list, tools/call and
ping, and ignores notifications.
"""

import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time

ROOT = os.getcwd()
LOG = os.path.join(ROOT, ".toolcache_log.jsonl")
MAX_OUTPUT = 60_000
TIMEOUT = 20  # seconds; pi-mcp gives up on a request after 30
AUDIT_TIMEOUT = 8
SKIP = {".git", "__pycache__", "node_modules", ".venv"}
BANDS, BAND_BITS = 21, 3  # LSH over the 64-bit SimHash: any two within BANDS - 1 bits share a band
NEAR_BITS = 20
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
            "workspace, and answer its exit code and output; it gets no stdin and is stopped after 20 s. A repeat of an "
            "earlier identical command, with no file in the workspace changed since, answers [cached] with the earlier "
            "call's number: its output is still exact. Pass fresh: true to run it again anyway."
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


def normal_command(command):
    """The command as bash reads it, with each run of unquoted spaces and tabs made one space and each line trimmed;
    as it is when it holds a construct where spacing can be data or quotes do not pair as tracked here."""
    if any(mark in command for mark in ("#", "`", "<<", "$'", "${")):
        return command
    out, quote, i = [], None, 0
    while i < len(command):
        char = command[i]
        if quote == "'":
            out.append(char)
            quote = None if char == "'" else quote
            i += 1
        elif char == "\\" and i + 1 < len(command):
            out.append(command[i:i + 2])
            i += 2
        elif quote == '"':
            out.append(char)
            quote = None if char == '"' else quote
            i += 1
        elif char in "'\"":
            out.append(char)
            quote = char
            i += 1
        elif char in " \t\n":
            end = i
            while end < len(command) and command[end] in " \t\n":
                end += 1
            out.append("\n" if "\n" in command[i:end] else " ")
            i = end
        else:
            out.append(char)
            i += 1
    if quote:
        return command
    return "".join(out).strip()


def read_span(arguments):
    """A read's line span as read_file takes it: the first line (1-based) and the count, None for to the end."""
    start = max(int(arguments.get("offset") or 1), 1)
    limit = arguments.get("limit")
    return start, int(limit) if limit else None


def keys(name, arguments):
    """The call's exact key (its arguments as given), its normalized key and the text its SimHash is taken over."""
    if name == "read":
        path = os.path.normpath(os.path.join(ROOT, str(arguments["path"])))
        start, count = read_span(arguments)
        exact = json.dumps(["read", arguments.get("path"), arguments.get("offset"), arguments.get("limit")])
        return exact, json.dumps(["read", path, start, count]), f"read {os.path.relpath(path, ROOT)} {start} {count}"
    command = str(arguments["command"])
    normal = normal_command(command)
    return json.dumps(["run", command]), json.dumps(["run", normal]), f"run {normal}"


def simhash(text):
    """A 64-bit SimHash over the text's tokens, pairs of adjacent tokens and character trigrams."""
    tokens = re.findall(r"\w+|[^\w\s]", text)
    flat = " ".join(text.split())
    weights = [0] * 64
    for feature in tokens + [f"{a} {b}" for a, b in zip(tokens, tokens[1:])] + [flat[i:i + 3] for i in range(max(1, len(flat) - 2))]:
        value = int.from_bytes(hashlib.blake2b(feature.encode(), digest_size=8).digest(), "big")
        for bit in range(64):
            weights[bit] += 1 if value >> bit & 1 else -1
    return sum(1 << bit for bit in range(64) if weights[bit] > 0)


def bands(value):
    return [(band, value >> (band * BAND_BITS) & ((1 << BAND_BITS) - 1)) for band in range(BANDS)]


def snapshot():
    found = {}
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP]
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


def sha(text):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


class Cache:
    def __init__(self):
        self.epoch, self.seen, self.writes = 0, snapshot(), Bloom()
        self.entries, self.calls, self.exact_seen = {}, [], set()
        self.lsh = {}  # (tool, band, value) -> numbers of earlier calls

    def observe(self):
        """Record every file changed since the last look as written in a new epoch."""
        now = snapshot()
        changed = [path for path in now.keys() | self.seen.keys() if now.get(path) != self.seen.get(path)]
        if changed:
            self.epoch += 1
            for path in changed:
                self.writes.add(f"{path}@{self.epoch}")
        self.seen = now

    def written_since(self, path, epoch):
        return any(f"{path}@{later}" in self.writes for later in range(epoch + 1, self.epoch + 1))

    def near(self, name, value, key):
        """The nearest earlier call of the same tool with another normalized key within NEAR_BITS bits, and its distance."""
        best = None
        for band in bands(value):
            for number in self.lsh.get((name, *band), ()):
                other = self.calls[number - 1]
                if other["key"] == key:
                    continue
                bits = bin(other["simhash"] ^ value).count("1")
                if bits <= NEAR_BITS and (best is None or (bits, -number) < (best[1], -best[0])):
                    best = (number, bits)
        return best

    def call(self, name, arguments):
        """The call's answer, whether it failed, and its audit to run once the answer is sent (or None)."""
        self.observe()
        started = time.monotonic()
        exact, key, text_for_hash = keys(name, arguments)
        value = simhash(text_for_hash)
        number = len(self.calls) + 1
        record = {"call": number, "tool": name, "epoch": self.epoch}
        entry = self.entries.get(key)
        earlier = next((c for c in reversed(self.calls) if c["key"] == key), None)
        if earlier is not None:
            record.update(bucket="exact" if exact in self.exact_seen else "normalized", of=earlier["call"])
        elif (found := self.near(name, value, key)) is not None:
            record.update(bucket="near", of=found[0], bits=found[1])
        else:
            record["bucket"] = "first"
        self.calls.append({"call": number, "key": key, "simhash": value, "out": None, "epoch": self.epoch, "record": record})
        self.exact_seen.add(exact)
        for band in bands(value):
            self.lsh.setdefault((name, *band), []).append(number)

        if entry is not None and self.valid(name, arguments, entry):
            text = f"[cached] Unchanged: same result as toolcache call {entry['call']} above."
            self.calls[-1]["out"] = entry["out"]
            record.update(served=True, of=entry["call"], chars=len(text), chars_saved=entry["size"], seconds=round(time.monotonic() - started, 3))
            seen = self.seen
            return text, False, lambda: self.audit(record, name, arguments, entry, seen)

        if name == "read":
            path = os.path.normpath(os.path.join(ROOT, str(arguments["path"])))
            text, failed = read_file(path, *read_span(arguments))
            self.entries[key] = {"call": number, "epoch": self.epoch, "sha": digest(path), "out": sha(text), "size": len(text)}
        else:
            before = self.epoch
            text, failed, stopped = run_command(str(arguments["command"]), TIMEOUT)
            self.observe()  # files the command wrote invalidate every entry that depends on them
            if self.epoch == before and not stopped:
                self.entries[key] = {"call": number, "epoch": self.epoch, "out": sha(text), "size": len(text)}
            else:
                self.entries.pop(key, None)  # a command that writes, or was stopped, is never answered from the cache
                record["wrote" if self.epoch != before else "stopped"] = True
        out = sha(text)
        self.calls[-1]["out"] = out
        if record["bucket"] != "first":
            compared = self.calls[record["of"] - 1]
            record["same_output"] = compared["out"] == out
            record["files_changed_since"] = compared["epoch"] != record["epoch"]
        if arguments.get("fresh"):
            record["fresh"] = True
        record.update(served=False, chars=len(text), seconds=round(time.monotonic() - started, 3))
        return text, failed, None

    def valid(self, name, arguments, entry):
        if name == "read":
            path = os.path.normpath(os.path.join(ROOT, str(arguments["path"])))
            return not self.written_since(os.path.relpath(path, ROOT), entry["epoch"]) and digest(path) == entry["sha"]
        return not arguments.get("fresh") and entry["epoch"] == self.epoch

    def audit(self, record, name, arguments, entry, seen):
        """Run a cached call again, unless a file changed since it was answered, and compare the outputs."""
        started = time.monotonic()
        if snapshot() != seen:
            record["audit"] = "skipped"
            return
        if name == "read":
            text, _ = read_file(os.path.normpath(os.path.join(ROOT, str(arguments["path"]))), *read_span(arguments))
        else:
            text, _, stopped = run_command(str(arguments["command"]), AUDIT_TIMEOUT)
            if snapshot() != seen:
                record["audit_wrote"] = True
            if stopped:
                record.update(audit="skipped", audit_stopped=True, audit_seconds=round(time.monotonic() - started, 3))
                return
        record["audit"] = "same" if sha(text) == entry["out"] else "differs"
        record["audit_seconds"] = round(time.monotonic() - started, 3)


def read_file(path, start, count):
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            lines = handle.read().splitlines(keepends=True)
    except OSError as error:
        return f"error: {error}", True
    chosen = lines[start - 1:start - 1 + count] if count else lines[start - 1:]
    text = "".join(chosen)
    return (text[:MAX_OUTPUT] + "\n[output cut]" if len(text) > MAX_OUTPUT else text), False


RUNNING = None  # the command running now, whose process group is killed if the server is stopped


def run_command(command, timeout):
    """The command's answer, whether it failed, and whether it was stopped: run under bash in the workspace with no stdin,
    in a process group of its own, which is killed whole after `timeout` seconds."""
    global RUNNING
    process = subprocess.Popen(
        ["bash", "-c", command], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True
    )
    RUNNING = process
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_group(process)
        process.wait()
        for pipe in (process.stdout, process.stderr):
            pipe.close()  # unread: a process that left the group may still hold them open
        return f"error: stopped after {timeout} s", True, True
    finally:
        RUNNING = None
    text = f"exit code {process.returncode}\n{stdout}{stderr}"
    return (text[:MAX_OUTPUT] + "\n[output cut]" if len(text) > MAX_OUTPUT else text), process.returncode != 0, False


def kill_group(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except OSError:
        pass


CACHE = None


def shutdown(*_):
    """On SIGTERM: kill a running command's process group, write the log and exit."""
    if RUNNING is not None:
        kill_group(RUNNING)
    write_log()
    sys.exit(0)


def write_log(*_):
    """Write every call's record to the workspace, once, when the client closes the server."""
    global CACHE
    cache, CACHE = CACHE, None
    if cache is None:
        return
    try:
        with open(LOG, "w", encoding="utf-8") as handle:
            for call in cache.calls:
                handle.write(json.dumps(call["record"]) + "\n")
    except OSError:
        pass


def answer(request):
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "toolcache", "version": "3.0.0"}}, None
    if method == "ping":
        return {}, None
    if method == "tools/list":
        return {"tools": TOOLS}, None
    if method == "tools/call" and params.get("name") in ("read", "run"):
        arguments = params.get("arguments") or {}
        try:
            text, failed, then = CACHE.call(params["name"], arguments)
        except Exception as error:  # a bad argument, or anything else: an error answer, never a dead server
            text, failed, then = f"error: {type(error).__name__}: {error}", True, None
        return {"content": [{"type": "text", "text": text}], "isError": failed}, then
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
        then = None
        try:
            result, then = answer(request)
            reply = {"jsonrpc": "2.0", "id": request["id"], "result": result}
        except LookupError as error:
            reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
        print(json.dumps(reply), flush=True)
        if then is not None:
            try:
                then()
            except Exception:  # the audit only measures: it never stops the server
                pass
    write_log()


if __name__ == "__main__":
    main()
