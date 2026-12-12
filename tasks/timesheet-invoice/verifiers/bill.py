"""The shared solver and check of timesheet-invoice: EXPECTED is computed from the case's own Toggl exports, read from
use-cases/files/, with the rates and period the message gives; the agent's <answer> lines must equal it."""

import csv
import datetime
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def entries(case: str) -> list[dict]:
    """Every time entry of every Toggl export (.csv) in the case's folder."""
    out = []
    for path in sorted((FILES / case).glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            out.extend(csv.DictReader(handle))
    return out


def tenths(duration: str) -> int:
    """An entry's billed time in tenths of an hour: its duration rounded up to the next 6 minutes."""
    hours, minutes, seconds = (int(part) for part in duration.split(":"))
    total = hours * 3600 + minutes * 60 + seconds
    return -(-total // 360)


def money(amount: Decimal) -> str:
    return f"${amount:,.2f}"


def invoice(case: str, first: str, last: str, client_rates: dict[str, int], project_rates: dict[str, int]) -> list[str]:
    """The invoice lines for entries starting from day `first` to day `last` (ISO dates), both inclusive."""
    first_day, last_day = datetime.date.fromisoformat(first), datetime.date.fromisoformat(last)
    billed: dict[str, list[int]] = {}  # client -> [tenths, tenths x rate]
    for entry in entries(case):
        day = datetime.date.fromisoformat(entry["Start date"])
        tags = {tag.strip() for tag in entry["Tags"].split(",") if tag.strip()}
        if not first_day <= day <= last_day or entry["Billable"] != "Yes" or "no-charge" in tags:
            continue
        client = entry["Client"]
        rate = project_rates.get(entry["Project"], client_rates[client])
        units = tenths(entry["Duration"])
        totals = billed.setdefault(client, [0, 0])
        totals[0] += units
        totals[1] += units * rate
    lines, hours, amount = [], 0, Decimal(0)
    for client in sorted(billed):
        units, value = billed[client]
        if not units:
            continue
        cents = (Decimal(value) / 10).quantize(Decimal("0.01"), ROUND_HALF_UP)
        lines.append(f"{client}: {units // 10}.{units % 10} h, {money(cents)}")
        hours += units
        amount += cents
    lines.append(f"Total: {hours // 10}.{hours % 10} h, {money(amount)}")
    return lines


def answer_lines(run):
    entries_ = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries_ if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_invoice(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every client's hours and amount, and the total"}
