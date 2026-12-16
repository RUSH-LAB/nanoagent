"""An MCP server with one tool, run_python: a whole Python program run in one call, its output returned. Standard
library only.

MCP over stdio is JSON-RPC 2.0, one message per line: the harness starts this program and writes requests to its
stdin, and it answers each on stdout. It answers initialize, tools/list, tools/call and ping, and ignores
notifications (messages with no id). The program runs with this server's Python (the task's environment) in the
server's working folder, inside the run's sandbox, as the harness's own shell commands do.
"""

import json
import subprocess
import sys

TIMEOUT = 120
LIMIT = 20000
TOOL = {
    "name": "run_python",
    "description": (
        "Run a complete Python program in the working folder and return what it printed (stdout, then stderr) and its "
        f"exit code. It can read and write the folder's files. Stops it after {TIMEOUT} seconds. Use it to read inputs, "
        "compute and print results in one call."
    ),
    "inputSchema": {"type": "object", "properties": {"code": {"type": "string", "description": "The Python program."}},
                    "required": ["code"]},
}


def run(code: str) -> tuple[str, bool]:
    try:
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return f"error: the program ran longer than {TIMEOUT} seconds and was stopped", True
    text = done.stdout + (f"\n[stderr]\n{done.stderr}" if done.stderr else "") + f"\n[exit code {done.returncode}]"
    if len(text) > LIMIT:
        text = text[:LIMIT] + f"\n[output cut at {LIMIT} characters]"
    return text, done.returncode != 0


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                "serverInfo": {"name": "pyrun", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "run_python":
        text, failed = run(str(params.get("arguments", {}).get("code", "")))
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
