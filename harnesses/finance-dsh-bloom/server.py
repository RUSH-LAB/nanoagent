"""Read workspace CSV records over stdio MCP. State lives for one server process."""
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

TOOL = {
    "name": "read_filing",
    "description": "Read a workspace CSV. With no filename, read the only CSV or list choices. "
                   "Rows are numbered from 1 including headings. End is inclusive.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "filename": {"type": "string"},
            "start": {"type": "integer", "minimum": 1},
            "end": {"type": "integer", "minimum": 1},
            "refresh": {"type": "boolean", "description": "Return prior rows in full."},
        },
        "additionalProperties": False,
    },
}


class RowHistory:
    """A Bloom hit triggers an exact check so collisions cannot hide fresh data."""

    def __init__(self, bits=8192):
        self.bitmap = bytearray((bits + 7) // 8)
        self.bits = bits
        self.seen = set()
        self.false_hits = 0

    def repeated(self, key):
        digest = hashlib.blake2b(key, digest_size=16).digest()
        indexes = [int.from_bytes(digest[i:i + 4], "big") % self.bits for i in range(0, 16, 4)]
        hit = all(self.bitmap[i // 8] & (1 << (i % 8)) for i in indexes)
        if hit and key in self.seen:
            return True
        if hit:
            self.false_hits += 1
        for i in indexes:
            self.bitmap[i // 8] |= 1 << (i % 8)
        self.seen.add(key)
        return False


def read_filing(history, filename=None, start=1, end=None, refresh=False):
    files = {p.name: p for p in Path.cwd().glob("*.csv") if not p.is_symlink() and p.is_file()}
    if filename is None:
        if len(files) != 1:
            return "Workspace CSVs: " + json.dumps(sorted(files))
        filename = next(iter(files))
    if filename not in files:
        raise ValueError("Choose a listed workspace CSV.")
    with files[filename].open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    if end is None:
        end = len(rows)
    if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(rows):
        raise ValueError(f"Use a range within 1 to {len(rows)}.")
    if not isinstance(refresh, bool):
        raise ValueError("refresh must be a boolean")
    output = [f"{filename} | rows {start}-{end} of {len(rows)}"]
    previous = None
    for number in range(start, end + 1):
        buf = io.StringIO(newline="")
        csv.writer(buf).writerow(rows[number - 1])
        line = buf.getvalue()[:-2]
        key = json.dumps([filename, number, rows[number - 1]]).encode()
        repeat = history is not None and history.repeated(key)
        if repeat and not refresh:
            if previous is None:
                previous = number
            continue
        if previous is not None:
            output.append(f"[rows {previous}-{number - 1} unchanged, see earlier]")
            previous = None
        output.append(f"{number}|{line}")
    if previous is not None:
        output.append(f"[rows {previous}-{end} unchanged, see earlier]")
    return "\n".join(output)


def dispatch(method, params, history):
    if method == "initialize":
        return {"protocolVersion": params["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "finance", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call":
        if params["name"] != TOOL["name"]:
            raise ValueError("Unknown tool")
        try:
            text = read_filing(history, **params.get("arguments", {}))
        except (OSError, csv.Error, ValueError, TypeError) as error:
            return {"isError": True, "content": [{"type": "text", "text": str(error)}]}
        return {"content": [{"type": "text", "text": text}]}
    raise NotImplementedError


def main():
    history = None if "--plain" in sys.argv else RowHistory()
    for line in sys.stdin:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if "id" not in request:
                continue
            reply["id"] = request["id"]
            reply["result"] = dispatch(request["method"], request.get("params", {}), history)
        except NotImplementedError:
            reply["error"] = {"code": -32601, "message": "Unknown method"}
        except (KeyError, TypeError, ValueError) as error:
            reply["error"] = {"code": -32602, "message": str(error)}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
