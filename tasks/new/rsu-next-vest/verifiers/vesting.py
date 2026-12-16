"""The skill's rules as code: a case's grants read from its equity portal export (CSV) and award notices (text),
rendered for the run's date, each grant's vests, the next vest's answer lines and the check of the final reply.

The grant files a scenario's folder may hold, each read after its date placeholders are rendered:

- A ``.csv`` file is an equity portal export, one grant per row, read by these columns: ``Grant Number``,
  ``Award Type`` (only ``RSU`` counts), ``Status`` (``Cancelled``, ``Canceled`` or ``Forfeited`` is left out),
  ``Vest Start Date`` (``MM/DD/YYYY``), ``Shares Granted`` (a whole number, thousands separators allowed) and
  ``Vesting Schedule``. Other columns (``Grant Date``, ``Exercise Price``) are not read.
- Any other file is an award notice for one RSU grant, read from its lines ``Award Number: ...``,
  ``Vesting Commencement Date: ...`` (like ``March 1, 2025``), ``Number of Restricted Stock Units: ...`` and
  ``Vesting Schedule: ...``; the rest of the text is not read.

A schedule is ``<N> years``, then optionally ``, <C> year cliff`` or ``, <C> month cliff``, then ``, monthly``,
``, quarterly``, ``, semiannual`` or ``, annual``, then optionally ``, <p1>/<p2>/...``, one yearly percentage per year
summing to 100 (``4 years, 1 year cliff, semiannual, 5/15/40/40``). The cliff is a whole number of periods. A grant
number read twice counts once, as the file read first (files in name order) gives it. Anything else (a missing
column or line, another date form, an unreadable schedule) raises ValueError."""

import calendar
import csv
import io
import json
import math
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from rundate import render

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
PERIODS = {"monthly": 1, "quarterly": 3, "semiannual": 6, "annual": 12}
SCHEDULE = re.compile(r"(\d+) years?(?:, (\d+) (year|month)s? cliff)?, (monthly|quarterly|semiannual|annual)(?:, ([\d/]+))?", re.I)


@dataclass(frozen=True)
class Grant:
    number: str
    kind: str
    status: str
    start: date
    units: int
    schedule: str


def add_months(start: date, months: int) -> date:
    """``start``'s day of the month, ``months`` later, or the last day of that month if it is shorter."""
    year, month = divmod(start.month - 1 + months, 12)
    year += start.year
    return date(year, month + 1, min(start.day, calendar.monthrange(year, month + 1)[1]))


def vests(grant: Grant) -> list[tuple[date, int]]:
    """Each vest of ``grant``: its date and the whole units it releases, the units vested rounded down."""
    found = SCHEDULE.fullmatch(grant.schedule.strip())
    if not found:
        raise ValueError(f"grant {grant.number}: unreadable schedule {grant.schedule!r}")
    years, cliff, unit, often, weights = found.groups()
    months, period = 12 * int(years), PERIODS[often.lower()]
    cliff = 0 if cliff is None else int(cliff) * (12 if unit.lower() == "year" else 1)
    shares = None if weights is None else [int(w) for w in weights.split("/")]
    if cliff % period or (shares is not None and (len(shares) != int(years) or sum(shares) != 100)):
        raise ValueError(f"grant {grant.number}: inconsistent schedule {grant.schedule!r}")

    def fraction(m: int) -> Fraction:
        if shares is None:
            return Fraction(m, months)
        done, into = divmod(m, 12)
        return (sum(shares[:done]) + (shares[done] * Fraction(into, 12) if done < len(shares) else 0)) / Fraction(100)

    released, out = 0, []
    for m in range(period, months + 1, period):
        if m >= cliff:
            vested = math.floor(grant.units * fraction(m))
            out.append((add_months(grant.start, m), vested - released))
            released = vested
    return out


def read_export(text: str) -> list[Grant]:
    rows = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    return [Grant(row["Grant Number"].strip(), row["Award Type"].strip(), row["Status"].strip(),
                  datetime.strptime(row["Vest Start Date"].strip(), "%m/%d/%Y").date(),
                  int(row["Shares Granted"].replace(",", "")), row["Vesting Schedule"]) for row in rows]


def read_notice(text: str) -> list[Grant]:
    def field(name: str) -> str:
        found = re.search(rf"^\s*{name}:\s*(.+?)\s*$", text, re.M)
        if not found:
            raise ValueError(f"award notice without {name!r}")
        return found.group(1)

    return [Grant(field("Award Number"), "RSU", "Active",
                  datetime.strptime(field("Vesting Commencement Date"), "%B %d, %Y").date(),
                  int(field("Number of Restricted Stock Units").replace(",", "")), field("Vesting Schedule"))]


def grants(folder: Path, today: date) -> list[Grant]:
    """The grants in ``folder``, each file rendered for ``today``: a .csv is a portal export, a .txt an award notice."""
    found = []
    for path in sorted(folder.iterdir()):
        text = render(path.read_text(encoding="utf-8"), today)
        found += read_export(text) if path.suffix == ".csv" else read_notice(text)
    return found


def cents(amount: Decimal) -> str:
    return str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def expected(folder: Path, today: date, price: str, withholding: str | None = None, last_day: date | None = None) -> list[str]:
    """The answer lines of the next vest after ``today`` for the grant files in ``folder`` (any scenario's: a case's
    starting files, or new ones): the price and withholding percentage as the message gives them, and the last day,
    if the person is leaving."""
    counted = {}
    for grant in grants(folder, today):
        if grant.kind.upper() == "RSU" and grant.status.lower() not in ("cancelled", "canceled", "forfeited"):
            counted.setdefault(grant.number, grant)
    upcoming = [(when, number, units) for number, grant in counted.items() for when, units in vests(grant)
                if when > today and (last_day is None or when <= last_day)]
    if not upcoming:
        return ["Units vesting: 0", "Withheld: 0", "Net units: 0", "Gross value: 0.00", "Net value: 0.00"]
    first = min(when for when, _, _ in upcoming)
    vesting = sorted((number, units) for when, number, units in upcoming if when == first)
    rate = Fraction(Decimal(withholding or "0")) / 100
    total = sum(units for _, units in vesting)
    withheld = sum(math.ceil(units * rate) for _, units in vesting)
    return [
        *(f"Grant: {number} {units}" for number, units in vesting),
        f"Units vesting: {total}",
        f"Withheld: {withheld}",
        f"Net units: {total - withheld}",
        f"Gross value: {cents(total * Decimal(price))}",
        f"Net value: {cents((total - withheld) * Decimal(price))}",
    ]


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines: list[str]) -> dict:
    """The reply's answer lines against ``expected_lines``; the Grant lines may come in any order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    lines = sorted(line for line in lines if line.startswith("Grant: ")) + [line for line in lines if not line.startswith("Grant: ")]
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"the line {got!r} should be {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "matches"}
