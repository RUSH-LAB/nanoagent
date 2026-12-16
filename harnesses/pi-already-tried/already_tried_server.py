"""An MCP server with one tool, run: a shell command run in the workspace, with a Bloom-filter memory of the commands
already run on an unchanged workspace. Standard library only.

Each run is keyed by the command (whitespace collapsed) and a fingerprint of the workspace (every file's path, size and
modification time). Before running, the key is looked up in a Bloom filter of the keys already run: a hit means the same
command already ran on this same workspace, so its output is already in the conversation, and the tool answers with a
short note instead of running it again (force runs it anyway). A miss runs the command and adds the key.

The filter has M = 8192 bits and K = 6 positions per key (double hashing of the key's SHA-256). With n keys its false
positive rate is about (1 - exp(-K n / M)) ** K: under 1e-6 for n = 100. A false positive would answer a note for a
command never run on this workspace; force is the way past it.

MCP over stdio is JSON-RPC 2.0, one message per line; the server answers initialize, tools/list, tools/call and ping,
and ignores notifications (messages with no id).
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

M, K = 8192, 6
TIMEOUT = 300  # seconds a command may take
LIMIT = 30000  # characters of output returned; the rest is cut from the middle
NOTE = ("Not run again: this exact command already ran while the workspace was in this same state, so its output is "
        "unchanged and already in the conversation above. Pass force true to run it anyway.")

TOOL = {
    "name": "run",
    "description": (
        "Run a shell command (bash) in the workspace and return its exit code and output. A command already run while "
        "the workspace was unchanged is not run again: you get a short note instead, since its output is already in "
        "the conversation. Set force to true to run it again anyway."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {"command": {"type": "string"}, "force": {"type": "boolean"}},
        "required": ["command"],
    },
}


class Bloom:
    def __init__(self) -> None:
        self.bits = 0

    @staticmethod
    def positions(key: str) -> list[int]:
        digest = hashlib.sha256(key.encode()).digest()
        first, second = int.from_bytes(digest[:8], "big"), int.from_bytes(digest[8:16], "big") | 1
        return [(first + index * second) % M for index in range(K)]

    def add(self, key: str) -> None:
        for bit in self.positions(key):
            self.bits |= 1 << bit

    def __contains__(self, key: str) -> bool:
        return all(self.bits >> bit & 1 for bit in self.positions(key))


def fingerprint(root: Path) -> str:
    """Every file under root (hidden ones too), by path, size and modification time, hashed."""
    digest = hashlib.sha256()
    for folder, folders, files in os.walk(root):
        folders.sort()
        for name in sorted(files):
            path = Path(folder) / name
            try:
                info = path.stat()
            except OSError:
                continue
            digest.update(f"{path.relative_to(root)}\0{info.st_size}\0{info.st_mtime_ns}\n".encode())
    return digest.hexdigest()


def execute(command: str) -> str:
    try:
        done = subprocess.run(["bash", "-c", command], capture_output=True, text=True, errors="replace", timeout=TIMEOUT)
        output, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired as error:
        output, code = f"{error.stdout or ''}{error.stderr or ''}\n(timed out after {TIMEOUT} s)", 124
    if len(output) > LIMIT:
        output = output[: LIMIT // 2] + f"\n... ({len(output) - LIMIT} characters cut) ...\n" + output[-LIMIT // 2:]
    return f"exit code {code}\n{output}"


MEMORY = Bloom()


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "already-tried", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "run":
        arguments = params.get("arguments") or {}
        command = " ".join(str(arguments.get("command", "")).split())
        if not command:
            return {"content": [{"type": "text", "text": "error: empty command"}], "isError": True}
        key = f"{command}\0{fingerprint(Path.cwd())}"
        if key in MEMORY and not arguments.get("force"):
            return {"content": [{"type": "text", "text": NOTE}], "isError": False}
        text = execute(str(arguments["command"]))
        MEMORY.add(key)
        return {"content": [{"type": "text", "text": text}], "isError": False}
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
