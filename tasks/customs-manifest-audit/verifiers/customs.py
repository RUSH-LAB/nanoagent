"""The five cases' shared solver: reads a shipment as the broker has it (the forwarder's manifest.csv, the tariff
schedule and the trade-measures bulletin) and audits it with the student's rules.audit."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from rules import audit

CASES = Path(__file__).resolve().parent.parent / "use-cases"
NAMES = {"WRONG_HS": "wrong HS code", "MISSING_LICENSE": "missing licence", "UNDERVALUED": "undervalued", "EMBARGOED_ORIGIN": "embargoed origin"}
ORDER = ("WRONG_HS", "MISSING_LICENSE", "UNDERVALUED", "EMBARGOED_ORIGIN")


def cents(text):
    whole, _, part = text.replace(",", "").partition(".")
    return int(whole) * 100 + int((part + "00")[:2])


def basis_points(percent):
    whole, _, part = percent.partition(".")
    return int(whole) * 100 + int((part + "00")[:2])


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def case(folder):
    """The student's case from the three files."""
    bulletin = (folder / "trade_measures.txt").read_text(encoding="utf-8")
    licensed = re.search(r"An import licence is required for all (.+) goods\.", bulletin)[1]
    embargoed = re.search(r"Imports originating in (.+) are prohibited\.", bulletin)[1]
    return SimpleNamespace(
        lines=[
            SimpleNamespace(
                line_id=row["Line"],
                category=row["Category"],
                material=row["Material"],
                declared_hs=row["HS code (declared)"],
                declared_value_cents=cents(row["Declared value (USD)"]),
                weight_grams=int(row["Net weight (kg)"].replace(".", "")),
                origin=row["Origin"],
                has_license=bool(row["Import licence no."].strip()),
            )
            for row in rows(folder / "manifest.csv")
        ],
        rules=[
            SimpleNamespace(
                category=row["Category"],
                material=row["Material"],
                hs_code=row["HS code"],
                duty_bp=basis_points(row["Duty rate (%)"]),
                floor_cents_per_kg=cents(row["Minimum value (USD per kg)"]),
            )
            for row in rows(folder / "tariff_schedule.csv")
        ],
        license_categories=[name.strip() for name in re.split(r",| and ", licensed) if name.strip()],
        embargoed_origins=[name.strip() for name in re.split(r",| and ", embargoed) if name.strip()],
        surcharges=[
            SimpleNamespace(origin=origin, surcharge_bp=basis_points(points))
            for origin, points in re.findall(r"^\s*([A-Z]{3}): an additional ([\d.]+) percentage points", bulletin, re.M)
        ],
        de_minimis_cents=cents(re.search(r"declared value of ([\d,]+\.\d\d) USD or less", bulletin)[1]),
    )


def solve(folder):
    """The answer's lines: each flagged line with its violations, in manifest order, then the total duty."""
    built = case(folder)
    findings, total = audit(built)
    lines = [
        f"{line.line_id}: " + ", ".join(NAMES[name] for name in ORDER if name in findings[line.line_id])
        for line in built.lines
        if line.line_id in findings
    ]
    return lines + [f"Total duty: {total // 100}.{total % 100:02d}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        wrong = next((got for got, want in zip(lines, expected) if got != want), None)
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}" + (f": {wrong!r} is wrong" if wrong else "")}
    return {"correct": True, "reason": "every flagged line and the total duty are right"}
