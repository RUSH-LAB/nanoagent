"""An MCP server with one tool, query: exact counts over a CSV, JSONL or text file in one call. Standard library only.

MCP over stdio is JSON-RPC 2.0, one message per line: the harness starts this program and writes requests to its
stdin, and it answers each on stdout. It answers initialize, tools/list, tools/call and ping, and ignores
notifications (messages with no id).
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

CONDITION = {
    "type": "object",
    "properties": {
        "column": {"type": "string"},
        "op": {"type": "string", "enum": ["=", "!=", "<", "<=", ">", ">=", "in", "not in", "contains", "regex"]},
        "value": {"description": "a string or number; a list for in and not in"},
    },
    "required": ["column", "op", "value"],
}
TOOL = {
    "name": "query",
    "description": (
        "Count a data file exactly in one call, reading every row (no sampling). A .csv file's rows are its records "
        "under its header, a .jsonl file's are its JSON objects, and any other file's are its lines, in one column "
        "`line`, or in the columns named by `pattern`'s named groups. Answers the columns, the rows in the file, the "
        "rows that pass `where` (all conditions must hold; < <= > >= compare as numbers when both sides are), and for "
        "each column in `columns` (default all) its distinct values and its value counts, most frequent first. With "
        "`group_by`, it answers instead each group's rows and, with `distinct`, the distinct values of that column in "
        "the group, the largest first. Lists stop at `limit` (default 50) and say how many more there are. Example: "
        '{"path": "access.csv", "where": [{"column": "status", "op": ">=", "value": 500}], "group_by": ["path"], '
        '"distinct": "user_id"}'
    ),
    "inputSchema": {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "the file, relative to the working directory"},
            "where": {"type": "array", "items": CONDITION},
            "columns": {"type": "array", "items": {"type": "string"}},
            "group_by": {"type": "array", "items": {"type": "string"}},
            "distinct": {"type": "string"},
            "pattern": {"type": "string", "description": "a regex with named groups, for a text file; lines it does not match are counted apart"},
            "limit": {"type": "integer", "minimum": 1},
        },
        "required": ["path"],
    },
}


def number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def holds(row: dict, condition: dict) -> bool:
    column, op, want = condition["column"], condition["op"], condition["value"]
    if column not in row:
        raise ValueError(f"no column {column!r}")
    have = row[column]
    if op in ("in", "not in"):
        if not isinstance(want, list):
            raise ValueError(f"{op} takes a list")
        found = str(have) in {str(w) for w in want}
        return found if op == "in" else not found
    if op == "contains":
        return str(want) in str(have)
    if op == "regex":
        return re.search(str(want), str(have)) is not None
    if op in ("=", "!="):
        a, b = number(have), number(want)
        same = a == b if a is not None and b is not None else str(have) == str(want)
        return same if op == "=" else not same
    a, b = number(have), number(want)
    if a is None or b is None:
        a, b = str(have), str(want)
    return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]


def rows(path: Path, pattern: str | None):
    """The file's columns and its rows, each a dict; for a text file with a pattern, the lines it did not match."""
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader.fieldnames or []), list(reader), 0
    if path.suffix == ".jsonl":
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        columns = list(dict.fromkeys(k for r in records for k in r))
        flat = [{k: v if isinstance(v, (str, int, float)) or v is None else json.dumps(v) for k, v in r.items()} for r in records]
        return columns, flat, 0
    lines = path.read_text(encoding="utf-8").splitlines()
    if not pattern:
        return ["line"], [{"line": line} for line in lines], 0
    regex = re.compile(pattern)
    if not regex.groupindex:
        raise ValueError("pattern needs named groups, such as (?P<level>[A-Z]+)")
    matched = [m.groupdict() for m in map(regex.search, lines) if m]
    return list(regex.groupindex), matched, len(lines) - len(matched)


def listed(counts: Counter, limit: int) -> dict:
    top = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))
    shown = {"distinct": len(counts), "counts": [[value, n] for value, n in top[:limit]]}
    if len(top) > limit:
        shown["more"] = len(top) - limit
    return shown


def query(args: dict) -> dict:
    path = Path(args["path"])
    if not path.is_file():
        raise ValueError(f"no file {args['path']!r}")
    columns, table, unmatched = rows(path, args.get("pattern"))
    passed = [r for r in table if all(holds(r, c) for c in args.get("where") or [])]
    limit = args.get("limit") or 50
    out = {"columns": columns, "rows": len(table), "rows_matched": len(passed)}
    if unmatched:
        out["lines_not_matching_pattern"] = unmatched
    if args.get("group_by"):
        keys, distinct = args["group_by"], args.get("distinct")
        for column in keys + ([distinct] if distinct else []):
            if column not in columns:
                raise ValueError(f"no column {column!r}")
        sizes, seen = Counter(), defaultdict(set)
        for r in passed:
            key = tuple(r.get(k) for k in keys)
            sizes[key] += 1
            if distinct:
                seen[key].add(r.get(distinct))
        groups = [{**dict(zip(keys, key)), "rows": n, **({f"distinct_{distinct}": len(seen[key])} if distinct else {})} for key, n in sizes.items()]
        groups.sort(key=lambda g: (-(g[f"distinct_{distinct}"] if distinct else g["rows"]), -g["rows"], json.dumps([g[k] for k in keys])))
        out["groups"] = len(groups)
        out["by_group"] = groups[:limit]
        if len(groups) > limit:
            out["more"] = len(groups) - limit
        if distinct:
            out[f"distinct_{distinct}_overall"] = len({r.get(distinct) for r in passed})
        return out
    wanted = args.get("columns") or columns
    for column in wanted:
        if column not in columns:
            raise ValueError(f"no column {column!r}")
    out["by_column"] = {c: listed(Counter(r.get(c) for r in passed), limit) for c in wanted}
    return out


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "data-query", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "query":
        try:
            text, failed = json.dumps(query(params.get("arguments") or {}), ensure_ascii=False), False
        except (ValueError, KeyError, re.error, csv.Error, json.JSONDecodeError, UnicodeDecodeError) as error:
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
