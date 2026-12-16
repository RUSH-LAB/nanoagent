"""The data catalog's usage API, driven from the command line. Run it from the folder that holds the usage session,
.usage/session.bin:

    python usage.py sources [<cursor>]                 one page of the catalog's listings
    python usage.py events <since> <until> [<cursor>]  one page of the usage events recorded on the days from <since>
                                                       to <until> (both YYYY-MM-DD, in UTC, both included)
    python usage.py wait <seconds>                     wait before calling again

<cursor> is the next_cursor the previous page gave, for the same listing. Pages hold 10 listings or 40 events; at most
4 calls (sources and events together) go through in each window of 60 seconds of the session's clock, which only
`wait` moves; a next_cursor is valid only for the listing it paged and for 120 seconds after its page."""

import json
import sys
import zlib
from datetime import date
from pathlib import Path

SESSION = Path(".usage/session.bin")
SOURCES_PAGE, EVENTS_PAGE, RATE_LIMIT, RATE_WINDOW, CURSOR_TTL, MAX_WAIT = 10, 40, 4, 60, 120, 3600


def load(path=SESSION):
    """The session: {"sources", "events", "now", "used", "issued": [[cursor, listing, second]], "calls": [args]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def day(text):
    try:
        return date.fromisoformat(text) if len(text) == 10 else None
    except ValueError:
        return None


def wait(session, seconds):
    """The clock moves on, and a new window starts the count again."""
    if not 0 <= seconds <= MAX_WAIT:
        raise ValueError(f"seconds must be 0 to {MAX_WAIT}")
    before = session["now"] // RATE_WINDOW
    now = session["now"] + seconds
    return {**session, "now": now, "used": 0 if now // RATE_WINDOW != before else session["used"]}, {"now": now}


def page(session, listing, rows, size, cursor, key):
    """One page of rows, its next_cursor, the rate limit and the cursor's expiry."""
    if cursor is not None:
        issued = [when for given, paged, when in session["issued"] if given == cursor and paged == listing]
        if not issued:
            raise ValueError(f"unknown cursor: {cursor!r}; pass the next_cursor a previous page of the same listing returned")
        if session["now"] - issued[-1] > CURSOR_TTL:
            raise ValueError(f"cursor {cursor!r} expired {CURSOR_TTL} seconds after its page; list again without a cursor")
    if session["used"] >= RATE_LIMIT:
        raise ValueError(f"rate limited: wait {RATE_WINDOW - session['now'] % RATE_WINDOW} seconds before the next call")
    start = int(cursor.rsplit("-", 1)[1]) if cursor is not None else 0
    end = start + size
    next_cursor = f"{key}-{end}" if end < len(rows) else None
    issued = session["issued"] + ([[next_cursor, listing, session["now"]]] if next_cursor else [])
    session = {**session, "used": session["used"] + 1, "issued": issued}
    return session, {key: rows[start:end], "next_cursor": next_cursor}


def events_page(session, since, until, cursor):
    first, last = day(since), day(until)
    if first is None or last is None:
        raise ValueError("since and until are days written YYYY-MM-DD")
    if last < first:
        raise ValueError("until is before since")
    rows = [event for event in session["events"] if first <= date.fromisoformat(event["at"][:10]) <= last]
    return page(session, ["events", since, until], rows, EVENTS_PAGE, cursor, "events")


def call(session, arguments):
    """The session after one command, and what the API answers (or raises ValueError). Every call is recorded."""
    session = {**session, "calls": [*session["calls"], arguments]}
    if len(arguments) == 2 and arguments[0] == "wait" and arguments[1].isdigit():
        return wait(session, int(arguments[1]))
    if len(arguments) in (1, 2) and arguments[0] == "sources":
        return page(session, ["sources"], session["sources"], SOURCES_PAGE, arguments[1] if len(arguments) == 2 else None, "sources")
    if len(arguments) in (3, 4) and arguments[0] == "events":
        return events_page(session, arguments[1], arguments[2], arguments[3] if len(arguments) == 4 else None)
    raise ValueError(
        "usage: python usage.py sources [<cursor>] | python usage.py events <since> <until> [<cursor>] | python usage.py wait <seconds>"
    )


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
