"""Probe the Aqua Metrics API from the command line. Run it from the folder that holds the API session,
.api/session.bin:

    python api.py <METHOD> <path> [<name>=<value> ...]    one request, e.g. python api.py GET /v1/alerts offset=5

It prints the response body as JSON, or fails naming why (an operation the API's document does not declare, a
missing required param, a param sent twice, a bad value). Credentials are supplied for you; never pass a key. Every
request is recorded in the session.

The API is the student's mock Aqua Metrics API (src/plugin/api.py serve and engine.py page): observations come 5 per
response with a next_cursor whatever limit asks, stations 4 per page by default, alerts 5 per response by default."""

import json
import sys
import zlib
from pathlib import Path

SESSION = Path(".api/session.bin")
PAGE_SIZE, STATIONS_PER_PAGE, ALERTS_LIMIT = 5, 4, 5
CURSOR_PREFIX = "cursor-"


def load(path=SESSION):
    """The session: {"document": the OpenAPI document, "records": the API's data, "calls": [[method, path, params,
    {"body": text} or {"error": text}]]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def number(params, name, default, low, high):
    text = params.get(name, str(default))
    if not text.isdigit() or not low <= int(text) <= high:
        raise ValueError(f"{name} must be a whole number from {low} to {high}, not {text!r}")
    return int(text)


def page(items, cursor, size):
    start = 0
    if cursor is not None:
        offset = cursor.removeprefix(CURSOR_PREFIX)
        if not cursor.startswith(CURSOR_PREFIX) or not offset.isdigit() or int(offset) >= len(items):
            raise ValueError(f"unknown cursor: {cursor!r}; pass the next_cursor a previous page returned")
        start = int(offset)
    end = start + size
    return items[start:end], f"{CURSOR_PREFIX}{end}" if end < len(items) else None


def serve(session, method, path, params):
    """The response body for one request, as the student's serve gives it."""
    if method.lower() not in session["document"]["paths"].get(path, {}):
        raise ValueError(f"{method} {path} is not an operation the API's document declares")
    data = session["records"]
    if (path, method) == ("/v1/observations", "GET"):
        if "station_id" not in params:
            raise ValueError("station_id is required")
        rows = [row for row in data["observations"]
                if row["station_id"] == params["station_id"] and row["observed_on"] >= params.get("since", "")]
        page_rows, next_cursor = page(rows, params.get("cursor"), PAGE_SIZE)
        return {"data": {"items": page_rows, "count": len(page_rows)}, "next_cursor": next_cursor}
    if (path, method) == ("/v1/stations", "GET"):
        rows = [row for row in data["stations"] if row["country"] == params.get("country", row["country"])]
        size = number(params, "per_page", STATIONS_PER_PAGE, 1, 50)
        pages = max(1, -(-len(rows) // size))
        at = number(params, "page", 1, 1, 10_000)
        return {"results": rows[(at - 1) * size: at * size], "page": at, "total_pages": pages}
    if (path, method) == ("/v1/stations", "POST"):
        return {"station": {"id": "ST-010", "name": "New station", "country": "NO", "region": "west"}}
    if (path, method) == ("/v1/alerts", "GET"):
        rows = [row for row in data["alerts"] if row["severity"] == params.get("severity", row["severity"])]
        offset = number(params, "offset", 0, 0, 10_000)
        limit = number(params, "limit", ALERTS_LIMIT, 1, 20)
        return {"items": rows[offset: offset + limit], "offset": offset, "limit": limit, "total": len(rows)}
    if (path, method) == ("/v1/regions", "GET"):
        return data["regions"]
    return {"status": "ok", "version": session["document"]["info"]["version"]}


def call(session, method, path, pairs):
    """The session after one request, recorded, and its body as JSON text (or raises ValueError, also recorded)."""
    params = {}
    try:
        for pair in pairs:
            name, equals, value = pair.partition("=")
            if not equals or not name:
                raise ValueError(f"a param is <name>=<value>, not {pair!r}")
            if name in params:
                raise ValueError(f"{name} is sent twice; send each param once")
            params[name] = value
        body = json.dumps(serve(session, method, path, params), sort_keys=True)
    except ValueError as error:
        session["calls"].append([method, path, pairs, {"error": str(error)}])
        raise
    session["calls"].append([method, path, pairs, {"body": body}])
    return session, body


def main(arguments):
    if len(arguments) < 2:
        sys.exit("usage: python api.py <METHOD> <path> [<name>=<value> ...]")
    session = load()
    try:
        session, body = call(session, arguments[0].upper(), arguments[1], arguments[2:])
    except ValueError as error:
        save(session)
        sys.exit(str(error))
    save(session)
    print(json.dumps(json.loads(body), indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
