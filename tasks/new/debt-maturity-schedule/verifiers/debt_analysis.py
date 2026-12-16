import csv
import json
import re
from pathlib import Path

from debt_schedule import amount


def answer(path, company):
    with path.open(newline="", encoding="utf-8") as stream:
        next(csv.reader(stream))
        rows = list(csv.DictReader(stream))

    def one(column, label):
        matches = [r for r in rows if r[column] == label]
        if len(matches) != 1:
            raise ValueError(f"Expected one row for {column}={label}")
        return matches[0]

    if company == "amazon":
        remaining = 10000
        periods = sorted(
            (int(r["year_ended_december_31"]), amount(r["amount"]))
            for r in rows if r["year_ended_december_31"].isdigit()
        )
        for year, payment in periods:
            if year >= 2025:
                remaining -= payment
                if remaining < 0:
                    return [f"Year: {year}", f"Shortfall: {-remaining}"]
        raise ValueError("Reserve was sufficient for every disclosed year")

    if company == "meta":
        annual = {}
        for r in rows:
            label = r["year"]
            if label.isdigit():
                annual[int(label)] = amount(r["amount_in_millions"])
            elif "_through_" in label:
                start, end = map(int, label.split("_through_"))
                if amount(r["amount_in_millions"]) != 0:
                    raise ValueError("Cannot allocate a nonzero grouped period to years")
                annual.update({y: 0 for y in range(start, end + 1)})
        first = min(y for y, payment in annual.items() if payment > 0)
        cumulative = sum(annual[y] for y in range(2025, 2029))
        return [f"First year: {first}", f"Cumulative: {cumulative}"]

    if company == "gs":
        bucket = one("maturity", "2030_-_thereafter")
        combined = amount(bucket["group_inc"]) + amount(bucket["subsidiaries"])
        exact = (amount(one("maturity", "2030")["total"])
                 if any(r["maturity"] == "2030" for r in rows) else "not disclosed")
        return [f"Combined bucket: {combined}", f"Exact 2030: {exact}"]

    if company == "microsoft":
        fiscal = amount(one("year_ending_june_30", "2027")["amount"])
        # A schedule containing only June fiscal-year buckets cannot isolate Jan-Dec.
        calendar = "not disclosed"
        return [f"Fiscal 2027: {fiscal}", f"Calendar 2027: {calendar}"]

    if company == "citibank":
        fields = [("Parent", "citigroup_inc."), ("Bank", "bank"),
                  ("Broker-dealer", "broker-dealer"), ("Consolidated", "total")]
        result = []
        for label, entity in fields:
            row = one("entity", entity)
            change = amount(row["2026"]) - amount(row["2025"])
            result.append(f"{label}: {change}")
        return result

    raise ValueError(company)


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text())["entries"]
    replies = [e["content"] for e in entries if e["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    lines = [s.strip() for s in blocks[-1].splitlines() if s.strip()] if blocks else []
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"Expected {len(expected)} answer lines"}
    for line, target in zip(lines, expected):
        label, value = target.split(": ", 1)
        actual_label, sep, actual = line.partition(":")
        actual = actual.strip()
        if label in ("Year", "First year"):
            valid = actual == value
        elif value == "not disclosed":
            valid = actual == value
        else:
            valid = bool(re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)", actual))
            valid = valid and int(actual.replace(",", "")) == int(value)
        if not sep or actual_label.strip() != label or not valid:
            return {"correct": False, "reason": f"Expected {target!r}, received {line!r}"}
    return {"correct": True, "reason": "All requested fields agree with the filing"}
