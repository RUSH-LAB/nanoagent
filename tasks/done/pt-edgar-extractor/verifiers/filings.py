"""What every pt-edgar-extractor verifier shares: a parser of financial statement pages copied from a 10-K or 10-Q as
text (EDGAR's filing rendered with each table row on one line: its label, then its values in columns), which reads
the three figures SKILL.md asks for from the case's own file, and the check of the final reply's three lines."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
HEADING = re.compile(r"^(condensed )?consolidated (statements? of (operations|income)( and comprehensive (income|loss))?"
                     r"|income statements?|balance sheets?)$", re.I)
NUMBER = re.compile(r"^\(\d{1,3}(,\d{3})*(\.\d+)?\)$|^\d{1,3}(,\d{3})*(\.\d+)?$|^[—–-]$")
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
UNITS = {"thousands": 1_000, "millions": 1_000_000}


def statements(text):
    """{'operations' or 'balance': (unit multiplier, header lines, rows)}, each row (label, [values])."""
    found, current = {}, None
    for line in text.splitlines():
        if HEADING.match(line.strip()):
            kind = "balance" if "balance" in line.lower() else "operations"
            current = found[kind] = {"unit": 1, "header": [], "rows": []}
            continue
        if re.match(r"^(condensed )?consolidated statements? of ", line.strip(), re.I) or line.strip() == "Table of Contents":
            current = None
        if current is None:
            continue
        unit = re.search(r"\(in (thousands|millions)", line, re.I)
        if unit and not current["rows"] and current["unit"] == 1:
            current["unit"] = UNITS[unit[1].lower()]
            continue
        label, values = split_row(line)
        if values and not re.fullmatch(r"(19|20)\d\d", values[0]):
            current["rows"].append((label, values))
        elif not current["rows"]:
            current["header"].append(line)
    return {kind: (s["unit"], s["header"], s["rows"]) for kind, s in found.items()}


def split_row(line):
    """A row's label and its values: the trailing run of number-like fields."""
    fields = line.split()
    values = []
    while fields and NUMBER.match(fields[-1]):
        values.insert(0, fields.pop())
    return " ".join(fields), values


def amount(text, unit):
    if text in ("—", "–", "-"):
        return 0
    negative = text.startswith("(")
    return (-1 if negative else 1) * int(text.strip("()").replace(",", "").split(".")[0]) * unit


def column(header, count):
    """The index of the latest period's column, and for a quarterly statement its three-month one."""
    text = " ".join(header)
    dates = re.findall(rf"(?:{MONTHS})\s+\d{{1,2}},\s*((?:19|20)\d\d)", text)
    year_lines = [line.split() for line in header if line.split() and all(re.fullmatch(r"(19|20)\d\d", f) for f in line.split())]
    years = [int(year) for year in year_lines[-1]] if year_lines else []
    if len(years) != count:
        years = [int(year) for year in dates]
    if len(years) != count:
        raise ValueError(f"cannot match the columns {header!r} to {count} values")
    periods = re.findall(r"(Three|Six|Nine) Months Ended", text, re.I)
    candidates = range(count)
    if periods:
        width = count // len(periods)
        first = [p.lower() for p in periods].index("three") * width
        candidates = range(first, first + width)
    return max(candidates, key=lambda index: years[index])


def figure(statement, pick):
    unit, header, rows = statement
    label, values = pick(rows)
    return amount(values[column(header, len(values))], unit)


def revenue_row(rows):
    lines = [row for row in rows if re.match(r"^(total )?(net )?(revenues?|sales)\b", row[0], re.I)]
    totals = [row for row in lines if row[0].lower().startswith("total")]
    return (totals or lines)[0]


def net_income_row(rows):
    lines = [row for row in rows if re.match(r"^net (income|loss|earnings)", row[0], re.I) and "per share" not in row[0].lower()]
    own = [row for row in lines if "attributable to" in row[0].lower() and "controlling" not in row[0].lower()]
    return (own or lines)[0]


def assets_row(rows):
    return next(row for row in rows if row[0].lower() == "total assets")


def answer(name):
    """The three answer lines for the case's file use-cases/files/NNN/<name>."""
    (path,) = FILES.glob(f"*/{name}")
    found = statements(path.read_text(encoding="utf-8"))
    operations, balance = found["operations"], found.get("balance")
    values = (figure(operations, revenue_row), figure(operations, net_income_row),
              None if balance is None else figure(balance, assets_row))
    return [f"{label}: {'none' if value is None else value}"
            for label, value in zip(("Revenue", "Net income", "Total assets"), values)]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got == expected:
        return {"correct": True, "reason": "all three figures are right"}
    for want, have in zip(expected, got):
        if want != have:
            return {"correct": False, "reason": f"the answer has {have!r} where {want!r} belongs"}
    return {"correct": False, "reason": f"the answer is {got}, not the three lines {expected}"}
