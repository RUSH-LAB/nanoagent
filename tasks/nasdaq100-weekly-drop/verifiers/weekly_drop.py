"""The solver every nasdaq100-weekly-drop verifier shares, written from SKILL.md: the Nasdaq-100 members at the moment
asked about whose split-adjusted change from the start session's close to the end session's close, rounded to two
decimals half away from zero, is -5.00% or lower. Also what every verifier checks: the final reply's last <answer>
block holds exactly those symbols, one per line, in ascending order."""

import csv
import json
import re
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal, getcontext
from pathlib import Path

getcontext().prec = 50
FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
STAMP = "%Y-%m-%d %H:%M:%S"


def stamp(text):
    """A 'YYYY-MM-DD HH:MM[:SS]' New York time as a datetime."""
    return datetime.strptime(text if text.count(":") == 2 else text + ":00", STAMP)


def rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def load(case):
    """The case's starting files, read from tasks/nasdaq100-weekly-drop/use-cases/files/<case>/."""
    folder = FILES / case
    sessions = [(row["date"], stamp(f"{row['date']} {row['open']}"), stamp(f"{row['date']} {row['close']}")) for row in rows(folder / "calendar.csv")]
    trades = {}
    for row in rows(folder / "trades.csv"):
        trades.setdefault(row["symbol"], []).append((stamp(row["time"]), Decimal(row["price"])))
    snapshot = json.loads((folder / "constituents.json").read_text(encoding="utf-8"))
    return {
        "sessions": sorted(sessions),
        "trades": {symbol: sorted(prints) for symbol, prints in trades.items()},
        "as_of": stamp(snapshot["as_of"]),
        "members": [member["symbol"] for member in snapshot["members"]],
        "changes": sorted(rows(folder / "index_changes.csv"), key=lambda row: stamp(row["effective"])),
        "actions": rows(folder / "corporate_actions.csv"),
    }


def last_closed(sessions, moment):
    """The index of the latest session whose close is at or before moment."""
    return max(i for i, (_, _, close) in enumerate(sessions) if close <= moment)


def renames(data):
    """[(first date under the new symbol, old, new)] in date order."""
    return sorted((row["date"], row["symbol"], row["value"]) for row in data["actions"] if row["action"] == "rename")


def symbol_on(data, symbol, date):
    """The symbol a stock known as symbol at the moment asked about traded under on date."""
    for first, old, new in reversed(renames(data)):
        if symbol == new and date < first:
            symbol = old
    return symbol


def members_at(data, moment):
    """The members at moment: the snapshot, then each index change effective after it and by moment, then renames."""
    members = list(data["members"])
    for change in data["changes"]:
        if data["as_of"] < stamp(change["effective"]) <= moment:
            if change["action"] == "add":
                members.append(change["symbol"])
            else:
                members.remove(change["symbol"])
    for first, old, new in renames(data):
        if stamp(first + " 00:00") <= moment and old in members:
            members[members.index(old)] = new
    return members


def session_close(data, symbol, index):
    """The stock's close in session index: its last regular-session trade, else the previous session's close."""
    date, opens, closes = data["sessions"][index]
    regular = [price for when, price in data["trades"].get(symbol_on(data, symbol, date), []) if opens <= when <= closes]
    return regular[-1] if regular else session_close(data, symbol, index - 1)


def split_factor(data, symbol, start_date, end_date):
    """What the start close is multiplied by: M/N for each N-for-M split dated after the start session, by the end session."""
    factor = Decimal(1)
    for row in data["actions"]:
        if row["action"] == "split" and start_date < row["date"] <= end_date and row["symbol"] == symbol_on(data, symbol, row["date"]):
            new, old = (Decimal(part) for part in row["value"].split("-for-"))
            factor *= old / new
    return factor


def rounded_change(start, end):
    return ((end - start) / start * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def changes(data, moment):
    """{symbol: rounded % change over the week} for every member at moment."""
    end = last_closed(data["sessions"], moment)
    start = last_closed(data["sessions"], moment - timedelta(days=7))
    out = {}
    for symbol in members_at(data, moment):
        first = session_close(data, symbol, start) * split_factor(data, symbol, data["sessions"][start][0], data["sessions"][end][0])
        out[symbol] = rounded_change(first, session_close(data, symbol, end))
    return out


def weekly_drops(case, moment):
    """The members at moment (New York time, 'YYYY-MM-DD HH:MM') down 5.00% or more over the week, in ascending order."""
    return sorted(symbol for symbol, change in changes(load(case), stamp(moment)).items() if change <= Decimal("-5.00"))


def check(run, expected):
    """Whether the final reply's last <answer> block holds exactly the symbols of expected, one per line, in order."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    lines = [line.strip() for line in blocks[-1].splitlines() if line.strip()]
    if lines == expected:
        return {"correct": True, "reason": "the answer lists exactly the members down 5% or more, in order"}
    missing = [symbol for symbol in expected if symbol not in lines]
    extra = [line for line in lines if line not in expected]
    if missing or extra:
        return {"correct": False, "reason": f"the answer misses {missing} and wrongly has {extra}"}
    return {"correct": False, "reason": f"the answer lists {lines}, not in the order {expected}"}
