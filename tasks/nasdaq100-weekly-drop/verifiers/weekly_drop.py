"""The solver every nasdaq100-weekly-drop verifier shares, written from SKILL.md: the Nasdaq-100 members at the moment
asked about whose split-adjusted change from the start session's close (for a stock that joined during the week, the
close before it joined) to the end session's close, rounded to two decimals half away from zero, is -5.00% or lower.
Also what every verifier checks: the final reply's last <answer> block holds exactly those, one "SYMBOL -x.xx%" line
each, in ascending order of symbol.

The structured files (calendar.csv, the tick file trades.csv with its cancels and corrections, and the member list
nasdaq100_<date saved>.csv, holding every change in force by the end of that date) are read from the case's starting files. What the
case's notices.txt says, in prose, is held by each verifier as NOTICES, one dict per notice in the order published:
    {"kind": "index", "index": name, "add": symbol, "remove": symbol, "effective": date, "when": "open" | "close"}
                                                     a change "prior to market open on" or "after the close of trading on" a date, or its revision
    {"kind": "withdrawn", "add": symbol, "remove": symbol}            a Nasdaq-100 change announced earlier will not happen
    {"kind": "split", "symbol": s (as of when published), "phrase": "for" | "additional" | "stock_dividend", "n": n, "m": m,
     "payable": date, "trading": date or None}   n-for-m, n additional for each m held, or an n% stock dividend
    {"kind": "rename", "symbol": old, "new": new, "date": date}
    {"kind": "spinoff", "symbol": s (as of when published), "ex": date, "factor": "0.8420"}
    {"kind": "dividend", ...}                                                              never adjusts anything
"""

import csv
import json
import re
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def stamp(text):
    """A 'YYYY-MM-DD HH:MM[:SS]' New York time as a datetime."""
    return datetime.strptime(text if text.count(":") == 2 else text + ":00", "%Y-%m-%d %H:%M:%S")


def rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def load(case, notices):
    """The case's starting files, read from tasks/nasdaq100-weekly-drop/use-cases/files/<case>/, and its notices."""
    folder = FILES / case
    sessions = [(row["date"], stamp(f"{row['date']} {row['open']}"), stamp(f"{row['date']} {row['close']}")) for row in rows(folder / "calendar.csv")]
    tape = rows(folder / "trades.csv")
    fixes = {(row["symbol"], row["orig_time"], row["orig_price"]): row for row in tape if row["type"] != "trade"}
    trades = {}
    for row in tape:
        if row["type"] != "trade":
            continue
        fix = fixes.get((row["symbol"], row["time"], row["price"]))
        if fix and fix["type"] == "cancel":
            continue
        price = fix["price"] if fix else row["price"]
        trades.setdefault(row["symbol"], []).append((stamp(row["time"]), Decimal(price)))
    [saved] = folder.glob("nasdaq100_*.csv")
    return {
        "sessions": sorted(sessions),
        "trades": {symbol: sorted(prints) for symbol, prints in trades.items()},
        "as_of": stamp(saved.stem.removeprefix("nasdaq100_") + " 23:59:59"),
        "members": [row["Symbol"] for row in rows(saved)],
        "notices": notices,
    }


def last_closed(sessions, moment):
    """The index of the latest session whose close is at or before moment."""
    return max(i for i, (_, _, close) in enumerate(sessions) if close <= moment)


def market_open(date):
    """A notice's "prior to market open on" or "at market open on" a date: in force from 09:30 that day."""
    return stamp(date + " 09:30")


def market_close(data, date):
    """A notice's "after the close of trading on" a date: in force from that session's close time."""
    return next(closes for day, _, closes in data["sessions"] if day == date)


def index_changes(data):
    """[(effective moment, added, removed)] of the Nasdaq-100 itself, each change at its latest published date, unless withdrawn."""
    latest = {}
    for notice in data["notices"]:
        if notice["kind"] == "index" and notice["index"] == "Nasdaq-100":
            latest[notice["add"], notice["remove"]] = market_open(notice["effective"]) if notice["when"] == "open" else market_close(data, notice["effective"])
        if notice["kind"] == "withdrawn":
            del latest[notice["add"], notice["remove"]]
    return sorted((moment, add, remove) for (add, remove), moment in latest.items())


def renames(data):
    """[(first date under the new symbol, old, new)] in date order."""
    return sorted((notice["date"], notice["symbol"], notice["new"]) for notice in data["notices"] if notice["kind"] == "rename")


def symbol_on(data, symbol, date):
    """The symbol a stock known as symbol at the moment asked about traded under on date."""
    for first, old, new in reversed(renames(data)):
        if symbol == new and date < first:
            symbol = old
    return symbol


def members_at(data, moment):
    """The members at moment: from the snapshot, every Nasdaq-100 change in force after it and by moment and every
    ticker change by moment, in time order (a change names each stock by the symbol it has when the change is in force)."""
    members = list(data["members"])
    events = [(effective, 0, add, remove) for effective, add, remove in index_changes(data) if data["as_of"] < effective <= moment]
    events += [(market_open(first), 1, old, new) for first, old, new in renames(data) if market_open(first) <= moment]
    for _, rename, first, second in sorted(events):
        if rename:
            members = [second if symbol == first else symbol for symbol in members]
        else:
            members.remove(second)
            members.append(first)
    return members


def joins(data, moment, after):
    """{symbol at moment: when the change adding it came into force} for each stock added after `after`, by moment."""
    out = {}
    for effective, add, _ in index_changes(data):
        if after < effective <= moment:
            out[add] = effective
    for first, old, new in renames(data):
        if market_open(first) <= moment and old in out:
            out[new] = out.pop(old)
    return out


def session_close(data, symbol, index):
    """The stock's close in session index: its last regular-session trade, else the previous session's close."""
    date, opens, closes = data["sessions"][index]
    regular = [price for when, price in data["trades"].get(symbol_on(data, symbol, date), []) if opens <= when <= closes]
    return regular[-1] if regular else session_close(data, symbol, index - 1)


def ratio(notice):
    """(new shares, old shares) of a split notice."""
    n, m = notice["n"], notice["m"]
    return {"for": (n, m), "additional": (n + m, m), "stock_dividend": (100 + n, 100)}[notice["phrase"]]


def ex_date(data, notice):
    """The first session at the new price: the date the notice gives, else the first session after the payable date."""
    return notice["trading"] or min(day for day, _, _ in data["sessions"] if day > notice["payable"])


def split_factor(data, symbol, start_date, end_date):
    """What the start close is multiplied by: M/N for each N-for-M split, and the factor of each spin-off, whose ex-date is
    after the start session's date and on or before the end session's date."""
    factor = Decimal(1)
    for notice in data["notices"]:
        if notice["kind"] == "spinoff" and start_date < notice["ex"] <= end_date and notice["symbol"] == symbol_on(data, symbol, notice["published"][:10]):
            factor *= Decimal(notice["factor"])
        if notice["kind"] == "split":
            date = ex_date(data, notice)
            if start_date < date <= end_date and notice["symbol"] == symbol_on(data, symbol, notice["published"][:10]):
                new, old = ratio(notice)
                factor *= Decimal(old) / Decimal(new)
    return factor


def rounded_change(start, end):
    return ((end - start) / start * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def changes(data, moment):
    """{symbol: rounded % change over the week} for every member at moment. A stock that joined during the week (after
    the start session's close) is measured from the latest session that closed by the time it joined."""
    sessions = data["sessions"]
    end = last_closed(sessions, moment)
    start = last_closed(sessions, moment - timedelta(days=7))
    joined = joins(data, moment, sessions[start][2])
    out = {}
    for symbol in members_at(data, moment):
        own = last_closed(sessions, joined[symbol]) if symbol in joined else start
        first = session_close(data, symbol, own) * split_factor(data, symbol, sessions[own][0], sessions[end][0])
        out[symbol] = rounded_change(first, session_close(data, symbol, end))
    return out


def weekly_drops(case, moment, notices):
    """The answer lines 'SYMBOL -x.xx%' of the members at moment (New York time, 'YYYY-MM-DD HH:MM') down 5.00% or more
    over the week, in ascending order of symbol."""
    found = changes(load(case, notices), stamp(moment))
    return [f"{symbol} {change}%" for symbol, change in sorted(found.items()) if change <= Decimal("-5.00")]


def check(run, expected):
    """Whether the final reply's last <answer> block holds exactly the lines of expected, in order (runs of whitespace
    inside a line count as one space)."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    lines = [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]
    if lines == expected:
        return {"correct": True, "reason": "the answer lists exactly the members down 5% or more, with their changes, in order"}
    missing = [line for line in expected if line not in lines]
    extra = [line for line in lines if line not in expected]
    if missing or extra:
        return {"correct": False, "reason": f"the answer misses {missing} and wrongly has {extra}"}
    return {"correct": False, "reason": f"the answer lists {lines}, not in the order {expected}"}
