"""The solver every nasdaq100-weekly-drop verifier shares, written from SKILL.md: the members in the case's
SODWeightings_<date>_NDX.xlsx whose change from their close in the start session (the latest session closed seven days
before the moment) to their close in the end session (the latest session closed by the moment), rounded to two
decimals half away from zero, is -5.00% or lower. Closes are each prices/<SYMBOL>.csv's Close/Last, never adjusted.
Also what every verifier checks: the final reply's last <answer> block holds exactly those, one "SYMBOL -x.xx%" line
each, in ascending order of symbol.
"""

import csv
import json
import re
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from openpyxl import load_workbook

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def members(folder):
    """The symbols the SOD weighting file lists, under its header row (Company Name, Security Symbol)."""
    [path] = folder.glob("SODWeightings_*_NDX.xlsx")
    rows = list(load_workbook(path, read_only=True).active.iter_rows(values_only=True))
    header = next(i for i, row in enumerate(rows) if row[:2] == ("Company Name", "Security Symbol"))
    return [row[1] for row in rows[header + 1:] if row[1]]


def closes(path):
    """{date: Close/Last} of a nasdaq.com historical price export."""
    with path.open(encoding="utf-8", newline="") as file:
        return {datetime.strptime(row["Date"], "%m/%d/%Y").date(): Decimal(row["Close/Last"].lstrip("$").replace(",", "")) for row in csv.DictReader(file)}


def close_time(day):
    """4:00 p.m., or 1:00 p.m. on the day after Thanksgiving (the fourth Thursday of November) and on December 24 and July 3."""
    thanksgiving = 22 + (3 - date(day.year, 11, 1).weekday()) % 7
    early = day in (date(day.year, 11, thanksgiving + 1), date(day.year, 12, 24), date(day.year, 7, 3))
    return datetime(day.year, day.month, day.day, 13 if early else 16)


def last_closed(sessions, moment):
    """The latest session (date) whose close is at or before moment."""
    return max(day for day in sessions if close_time(day) <= moment)


def rounded_change(start, end):
    return ((end - start) / start * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def changes(case, moment):
    """{symbol: rounded % change over the week} for every member, at moment (a New York datetime)."""
    folder = FILES / case
    prices = {symbol: closes(folder / "prices" / f"{symbol}.csv") for symbol in members(folder)}
    sessions = sorted(set().union(*prices.values()))
    end, start = last_closed(sessions, moment), last_closed(sessions, moment - timedelta(days=7))
    return {symbol: rounded_change(close[start], close[end]) for symbol, close in prices.items()}


def weekly_drops(case, moment):
    """The answer lines 'SYMBOL -x.xx%' of the members down 5.00% or more over the week as of moment (New York time,
    'YYYY-MM-DD HH:MM'), in ascending order of symbol."""
    found = changes(case, datetime.strptime(moment, "%Y-%m-%d %H:%M"))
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
