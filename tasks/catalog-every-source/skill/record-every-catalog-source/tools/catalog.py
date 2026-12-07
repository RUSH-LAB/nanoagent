"""The data catalog's API, driven from the command line. Run it from the folder that holds the catalog session,
.catalog/session.bin:

    python catalog.py list <domains> [<cursor>]   one page of the listings in those domains: "all", or names joined
                                                 by commas (climate,energy); <cursor> is the next_cursor a page gave
    python catalog.py wait <seconds>             wait before calling again

The API is the student's mock catalog API (src/plugin/listing.py, clock.py and engine.py): pages of 5 listings,
outdated ones included; at most 3 list calls in each window of 60 seconds of the session's clock, which only `wait`
moves; a next_cursor valid only for the domains it paged and for 120 seconds after its page."""

import json
import sys
import zlib
from pathlib import Path

SESSION = Path(".catalog/session.bin")
DOMAINS = ("climate", "health", "finance", "transport", "education", "energy")
PAGE_SIZE, RATE_LIMIT, RATE_WINDOW, CURSOR_TTL, MAX_WAIT = 5, 3, 60, 120, 3600
CURSOR_PREFIX = "cursor-"


def load(path=SESSION):
    """The session: {"sources": the catalog, "now", "used", "issued": [[cursor, domains, second]], "calls": [args]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def domains_of(text):
    if text == "all":
        return []
    names = sorted(set(text.split(",")))
    unknown = [name for name in names if name not in DOMAINS]
    if unknown:
        raise ValueError(f"unknown domain {unknown[0]!r}; the domains are {', '.join(DOMAINS)}, or all")
    return names


def wait(session, seconds):
    """The student's RateLimiter.wait: the clock moves on, and a new window starts the count again."""
    if not 0 <= seconds <= MAX_WAIT:
        raise ValueError(f"seconds must be 0 to {MAX_WAIT}")
    before = session["now"] // RATE_WINDOW
    now = session["now"] + seconds
    return {**session, "now": now, "used": 0 if now // RATE_WINDOW != before else session["used"]}, {"now": now}


def list_page(session, domains, cursor):
    """The student's list_sources: one page, its next_cursor, the rate limit and the cursor's expiry."""
    if cursor is not None:
        issued = [when for given, paged, when in session["issued"] if given == cursor and paged == domains]
        if not issued:
            raise ValueError(f"unknown cursor: {cursor!r}; pass the next_cursor a previous page of the same domains returned")
        if session["now"] - issued[-1] > CURSOR_TTL:
            raise ValueError(f"cursor {cursor!r} expired {CURSOR_TTL} seconds after its page; list again without a cursor")
    if session["used"] >= RATE_LIMIT:
        raise ValueError(f"rate limited: wait {RATE_WINDOW - session['now'] % RATE_WINDOW} seconds before the next call")
    listed = [source for source in session["sources"] if not domains or source["domain"] in domains]
    start = 0
    if cursor is not None:
        offset = cursor.removeprefix(CURSOR_PREFIX)
        if not cursor.startswith(CURSOR_PREFIX) or not offset.isdigit() or int(offset) >= len(listed):
            raise ValueError(f"unknown cursor: {cursor!r}; pass the next_cursor a previous page returned")
        start = int(offset)
    end = start + PAGE_SIZE
    next_cursor = f"{CURSOR_PREFIX}{end}" if end < len(listed) else None
    issued = session["issued"] + ([[next_cursor, domains, session["now"]]] if next_cursor else [])
    session = {**session, "used": session["used"] + 1, "issued": issued}
    return session, {"sources": listed[start:end], "next_cursor": next_cursor}


def call(session, arguments):
    """The session after one command, and what the API answers (or raises ValueError). Every call is recorded."""
    session = {**session, "calls": [*session["calls"], arguments]}
    if len(arguments) == 2 and arguments[0] == "wait" and arguments[1].isdigit():
        return wait(session, int(arguments[1]))
    if len(arguments) in (2, 3) and arguments[0] == "list":
        return list_page(session, domains_of(arguments[1]), arguments[2] if len(arguments) == 3 else None)
    raise ValueError("usage: python catalog.py list <domains|all> [<cursor>] | python catalog.py wait <seconds>")


def replay(session, calls):
    """The session after the recorded calls, each failing call kept as it failed."""
    for arguments in calls:
        try:
            session, _ = call(session, arguments)
        except ValueError:
            session = {**session, "calls": [*session["calls"], arguments]}
    return session


def main(arguments):
    session = load()
    try:
        session, answer = call(session, arguments)
    except ValueError as error:
        save({**session, "calls": [*session["calls"], arguments]})
        sys.exit(str(error))
    save(session)
    print(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
