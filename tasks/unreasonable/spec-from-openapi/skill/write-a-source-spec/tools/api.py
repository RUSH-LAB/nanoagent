"""Send one request to the vendor's API from the command line. Run it from the folder that holds the API session,
.api/session.bin:

    python api.py <METHOD> <path> [<name>=<value> ...]    one request, e.g. python api.py GET /v1/alerts offset=5

It prints the response body as JSON, or fails naming why (an operation the API's document does not declare, a
missing required param, a param sent twice, a bad value). Credentials are supplied for you; never pass a key. Every
request is recorded in the session.

The session is the API's own state: its OpenAPI document, how the live service answers each operation and the
records it serves. This program only plays the service: what it answers is what the vendor's API answers.
"""

import json
import re
import sys
import zlib
from pathlib import Path

SESSION = Path(".api/session.bin")
MOST = 10_000


def load(path=SESSION):
    """The session: {"document": the OpenAPI document, "api": {"<METHOD> <path>": how the service answers it},
    "records": {name: [record, ...]}, "calls": [[method, path, params, {"body": text} or {"error": text}]]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def number(params, name, default, low, high):
    text = params.get(name, str(default))
    if not text.isdigit() or not low <= int(text) <= high:
        raise ValueError(f"{name} must be a whole number from {low} to {high}, not {text!r}")
    return int(text)


def cut(items, cursor, size, prefix):
    """The page of ``items`` that ``cursor`` starts (None: the first) and the next page's cursor, None after the last."""
    start = 0
    if cursor is not None:
        offset = cursor.removeprefix(prefix)
        if not cursor.startswith(prefix) or not offset.isdigit() or int(offset) >= len(items):
            raise ValueError(f"unknown cursor: {cursor!r}; pass the cursor a previous response returned")
        start = int(offset)
    end = start + size
    return items[start:end], f"{prefix}{end}" if end < len(items) else None


def matches(record, field, op, value):
    """Whether ``record`` passes a filter: its field's value, as text, equal to ``value`` or (op "gte") not before it."""
    have = record.get(field)
    text = json.dumps(have) if isinstance(have, bool) else str(have)
    return text == value if op == "eq" else text >= value


def fill(template, values):
    """``template`` with each "@name" string replaced by ``values[name]``."""
    if isinstance(template, dict):
        return {key: fill(value, values) for key, value in template.items()}
    if isinstance(template, list):
        return [fill(value, values) for value in template]
    if isinstance(template, str) and template.startswith("@"):
        return values[template[1:]]
    return template


def serve(session, method, path, params):
    """The response body the vendor's service gives for one request; a request it refuses raises ValueError."""
    if method.lower() not in session["document"]["paths"].get(path, {}):
        raise ValueError(f"{method} {path} is not an operation the API's document declares")
    how = session["api"][f"{method} {path}"]
    for name in how.get("required", []):
        if name not in params:
            raise ValueError(f"{name} is required")
    if "body" in how:
        return how["body"]
    rows = session["records"][how["records"]]
    for name, rule in how.get("filters", {}).items():
        if name in params:
            if "pattern" in rule and not re.fullmatch(rule["pattern"], params[name]):
                raise ValueError(rule["error"].format(value=params[name]))
            rows = [row for row in rows if matches(row, rule["field"], rule.get("op", "eq"), params[name])]
    paging = how["paging"]
    kind, param = paging["type"], paging.get("param")
    size = paging.get("size", max(1, len(rows)))
    if paging.get("size_param"):
        size = number(params, paging["size_param"], size, 1, paging["max"])
    values = {"total": len(rows), "limit": size, **{name: session["records"][name] for name in how.get("sideload", [])}}
    if kind == "none":
        shown = rows
    elif kind == "offset":
        at = number(params, param, 0, 0, MOST)
        shown = rows[at : at + size]
        values["offset"] = at
    elif kind == "page":
        pages = max(1, -(-len(rows) // size))
        at = number(params, param, 1, 1, MOST)
        shown = rows[(at - 1) * size : at * size]
        values.update(page=at, total_pages=pages, next_page=at + 1 if at < pages else None)
    else:
        shown, values["next"] = cut(rows, params.get(param), size, paging["prefix"])
        values["has_more"] = values["next"] is not None
    values.update(rows=shown, count=len(shown))
    return fill(how["template"], values)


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
