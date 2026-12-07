"""The data catalog's API, driven from the command line; run it from the folder that holds the session, .catalog/:

    python catalog.py list [--domain D] [--format F] [--access A] [--license L] [--since YEAR] [--cursor C]
    python catalog.py fresh ID [ID ...]
    python catalog.py get ID
    python catalog.py wait SECONDS

Each call prints the API's JSON response, which carries the call's id, or its error. The catalog and the session's
state (the rate limit's clock and the log of every call) live in .catalog/session.bin.

The API is the student's mock catalog (src/plugin: sources.py, engine.py, listing.py, lookup.py, freshness.py,
clock.py) without its MCP server: list_sources reads a cached index that holds an older revision of 2 sources of every
domain, picked by the session's seed; check_fresh gives current etags; get_source gives current fields and answers at
most 2 calls more than the stale sources listed; the three share a limit of 4 calls per 60 seconds of the catalog's
clock, which only wait moves.
"""

import hashlib
import json
import sys
import zlib
from pathlib import Path

SESSION = Path(".catalog/session.bin")
PAGE_SIZE = 5
RATE_LIMIT, RATE_WINDOW = 4, 60
STALE_PER_DOMAIN = 2
STALE_FIELDS = ("access_method", "updated", "records", "version")
ACCESS_METHODS = ("rest", "file", "hub", "sql")
DETAIL_SLACK = 2
FRESH_BATCH = 10
MAX_WAIT = 3600
CURSOR_PREFIX = "cursor-"
CHOICES = {
    "domains": ("climate", "health", "finance", "transport", "education", "energy"),
    "formats": ("csv", "json", "parquet", "xml"),
    "access_methods": ACCESS_METHODS,
    "licenses": ("cc-by", "cc0", "odbl", "proprietary"),
}


def load(path=SESSION):
    """The session: {"seed", "sources": the catalog, current fields, in id order, "now", "used", "calls"}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def digest(*parts):
    return int(hashlib.sha256(":".join(map(str, parts)).encode()).hexdigest()[:12], 16)


def older_version(version):
    *head, last = version.split(".")
    if int(last) > 0:
        return ".".join([*head, str(int(last) - 1)])
    return ".".join(head) if head else "0.9"


def older(source, field, draw):
    """``field`` of ``source`` as an older revision held it; always different from the current value."""
    if field == "access_method":
        others = [method for method in ACCESS_METHODS if method != source["access_method"]]
        return others[draw % len(others)]
    if field == "updated":
        return source["updated"] - 1 - draw % 5
    if field == "records":
        return source["records"] - 1 - draw % (source["records"] // 10)
    return older_version(source["version"])


def stale(session):
    """source id -> the fields the cached index shows differently: STALE_PER_DOMAIN of every domain, by the seed."""
    shown, seed = {}, session["seed"]
    for domain in sorted({source["domain"] for source in session["sources"]}):
        ranked = sorted((s for s in session["sources"] if s["domain"] == domain), key=lambda s: digest(seed, s["id"]))
        for rank, source in enumerate(ranked[:STALE_PER_DOMAIN]):
            draw = digest(seed, source["id"], "field")
            field = "updated" if rank == 0 else STALE_FIELDS[draw % len(STALE_FIELDS)]
            shown[source["id"]] = {field: older(source, field, draw // len(STALE_FIELDS))}
    return shown


def etag(source_id, seed=None):
    revision = "current" if seed is None else f"cached-{seed}"
    return hashlib.sha256(f"{source_id}:{revision}".encode()).hexdigest()[:10]


def listed(session, source):
    older_fields = stale(session).get(source["id"])
    return {**source, "etag": etag(source["id"], session["seed"] if older_fields else None), **(older_fields or {})}


def matches(source, wanted):
    return all(not wanted[key] or source[key[:-1]] in wanted[key] for key in CHOICES) and source["updated"] >= wanted["updated_since"]


def matching(session, wanted):
    return [source for source in session["sources"] if matches(source, wanted)]


def acquire(session):
    if session["used"] >= RATE_LIMIT:
        raise ValueError(f"rate limited: wait {RATE_WINDOW - session['now'] % RATE_WINDOW} seconds before the next call")
    session["used"] += 1


def list_sources(session, given, call_id):
    acquire(session)
    found = matching(session, given["filter"])
    start = 0
    if given["cursor"] is not None:
        offset = given["cursor"].removeprefix(CURSOR_PREFIX)
        if not given["cursor"].startswith(CURSOR_PREFIX) or not offset.isdigit() or int(offset) >= len(found):
            raise ValueError(f"unknown cursor: {given['cursor']!r}; pass the next_cursor a previous page returned")
        start = int(offset)
    end = start + PAGE_SIZE
    return {"call_id": call_id, "sources": [listed(session, s) for s in found[start:end]],
            "next_cursor": f"{CURSOR_PREFIX}{end}" if end < len(found) else None}


def check_fresh(session, given, call_id):
    ids, known = given["ids"], {source["id"] for source in session["sources"]}
    if not 1 <= len(ids) <= FRESH_BATCH:
        raise ValueError(f"ask for 1 to {FRESH_BATCH} ids, not {len(ids)}")
    unknown = [source_id for source_id in ids if source_id not in known]
    if unknown:
        raise ValueError(f"unknown source ids: {unknown}; pass ids exactly as list lists them")
    if len(set(ids)) != len(ids):
        raise ValueError("ask for each id once")
    acquire(session)
    return {"call_id": call_id, "etags": [{"id": source_id, "etag": etag(source_id)} for source_id in ids]}


def get_source(session, given, call_id):
    answered = sum(1 for call in session["calls"] if call["tool"] == "get_source" and "response" in call)
    shown_stale = {s["id"] for call in session["calls"] if call["tool"] == "list_sources" and "response" in call
                   for s in call["response"]["sources"] if s["etag"] != etag(s["id"])}
    allowed = len(shown_stale) + DETAIL_SLACK
    if answered >= allowed:
        raise ValueError(f"get has answered {answered} calls, all this session allows so far: {allowed}, two more "
                         "than the stale sources list has shown. Use fresh to find which listed sources are stale")
    acquire(session)
    found = [source for source in session["sources"] if source["id"] == given["id"]]
    if not found:
        raise ValueError(f"unknown source id: {given['id']!r}; pass an id exactly as list lists it")
    return {"call_id": call_id, "source": found[0]}


def wait(session, given, call_id):
    if not 0 <= given["seconds"] <= MAX_WAIT:
        raise ValueError(f"seconds must be 0 to {MAX_WAIT}")
    before = session["now"] // RATE_WINDOW
    session["now"] += given["seconds"]
    if session["now"] // RATE_WINDOW != before:
        session["used"] = 0
    return {"call_id": call_id, "now": session["now"]}


TOOLS = {"list_sources": list_sources, "check_fresh": check_fresh, "get_source": get_source, "wait": wait}


def call(session, tool, given):
    """The session after one call, logged with its response or error, and that log entry."""
    session = json.loads(json.dumps(session))
    entry = {"call_id": f"call-{len(session['calls']) + 1:04d}", "tool": tool, "input": given}
    try:
        entry["response"] = TOOLS[tool](session, given, entry["call_id"])
    except ValueError as error:
        entry["error"] = str(error)
    session["calls"].append(entry)
    return session, entry


USAGE = ("usage: python catalog.py list [--domain D] [--format F] [--access A] [--license L] [--since YEAR] "
         "[--cursor C] | fresh ID [ID ...] | get ID | wait SECONDS")
FLAGS = {"--domain": "domains", "--format": "formats", "--access": "access_methods", "--license": "licenses"}


def parse(arguments):
    """(tool, input) from the command line; raises ValueError with what is wrong."""
    command, rest = (arguments[0], arguments[1:]) if arguments else ("", [])
    if command == "list":
        wanted, cursor = {**{key: [] for key in CHOICES}, "updated_since": 0}, None
        if len(rest) % 2:
            raise ValueError(f"{rest[-1]} needs a value")
        for flag, value in zip(rest[::2], rest[1::2]):
            if flag in FLAGS:
                if value not in CHOICES[FLAGS[flag]]:
                    raise ValueError(f"{flag} must be one of {', '.join(CHOICES[FLAGS[flag]])}, not {value!r}")
                wanted[FLAGS[flag]].append(value)
            elif flag == "--since" and value.isdigit():
                wanted["updated_since"] = int(value)
            elif flag == "--cursor":
                cursor = value
            else:
                raise ValueError(f"unknown option {flag} {value}")
        return "list_sources", {"filter": wanted, "cursor": cursor}
    if command == "fresh" and rest:
        return "check_fresh", {"ids": rest}
    if command == "get" and len(rest) == 1:
        return "get_source", {"id": rest[0]}
    if command == "wait" and len(rest) == 1 and rest[0].isdigit():
        return "wait", {"seconds": int(rest[0])}
    raise ValueError("unknown command")


def main(arguments):
    try:
        tool, given = parse(arguments)
    except ValueError as error:
        sys.exit(f"{error}\n{USAGE}")
    session, entry = call(load(), tool, given)
    save(session)
    if "error" in entry:
        sys.exit(f"error ({entry['call_id']}): {entry['error']}")
    print(json.dumps(entry["response"], indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
