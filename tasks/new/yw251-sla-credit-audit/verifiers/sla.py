"""Deterministic solver and reply checker for yw251-sla-credit-audit."""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def parse_utc(text: str) -> datetime:
    return datetime.strptime(text.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def month_bounds(year: int, month: int) -> tuple[datetime, datetime]:
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(year, month + 1, 1, tzinfo=timezone.utc)
    return start, end


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    ordered = sorted(intervals)
    merged = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def round_half_up(value: Fraction | Decimal, places: int) -> str:
    if isinstance(value, Fraction):
        # Convert exact rational to Decimal with plenty of precision, then perform exact half-up via rational arithmetic
        scale = 10**places
        scaled = value * scale
        floor_int = scaled.numerator // scaled.denominator
        remainder = scaled - floor_int
        if remainder >= Fraction(1, 2):
            rounded = floor_int + 1
        else:
            rounded = floor_int
        dec = Decimal(rounded) / Decimal(scale)
        return f"{dec:.{places}f}"
    quant = Decimal("1." + "0" * places) if places > 0 else Decimal("1")
    return f"{value.quantize(quant, rounding=ROUND_HALF_UP):.{places}f}"


def compute_audit(case: str, year: int, month: int) -> list[str]:
    folder = FILES / case
    contracts = json.loads((folder / "contracts.json").read_text(encoding="utf-8"))["services"]
    m_start, m_end = month_bounds(year, month)
    m_start_ts = int(m_start.timestamp())
    m_end_ts = int(m_end.timestamp())
    month_seconds = m_end_ts - m_start_ts

    per_service: dict[str, list[tuple[int, int]]] = {svc: [] for svc in contracts}
    with (folder / "incidents.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            svc = row["service"].strip()
            if svc not in contracts:
                continue
            if row["planned_maintenance"].strip().lower() == "true":
                continue
            cause = row["cause"].strip()
            if cause in contracts[svc]["excluded_causes"]:
                continue
            s_ts = int(parse_utc(row["start_utc"]).timestamp())
            e_ts = int(parse_utc(row["end_utc"]).timestamp())
            if e_ts <= s_ts:
                continue
            clipped_s = max(s_ts, m_start_ts)
            clipped_e = min(e_ts, m_end_ts)
            if clipped_e > clipped_s:
                per_service[svc].append((clipped_s, clipped_e))

    lines: list[str] = []
    total_credit = Decimal("0.00")
    for svc in sorted(contracts):
        merged = merge_intervals(per_service[svc])
        downtime = sum(e - s for s, e in merged)
        uptime_frac = Fraction((month_seconds - downtime) * 100, month_seconds)
        credit_pct = 0
        for tier in contracts[svc]["tiers"]:
            threshold = Fraction(Decimal(str(tier["below_uptime_pct"])))
            if uptime_frac < threshold and int(tier["credit_pct"]) > credit_pct:
                credit_pct = int(tier["credit_pct"])
        fee = Decimal(str(contracts[svc]["monthly_fee_usd"]))
        credit_dec = (fee * Decimal(credit_pct) / Decimal(100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        total_credit += credit_dec
        uptime_str = round_half_up(uptime_frac, 4)
        lines.append(f"{svc}: {downtime}s, {uptime_str}%, {credit_pct}%, ${credit_dec:.2f}")
    lines.append(f"Total credit: ${total_credit:.2f}")
    return lines


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_audit(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for have, want in zip(got, expected):
        if have != want:
            return {"correct": False, "reason": f"the answer has {have!r} where {want!r} belongs"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "all service SLA metrics and credits are right"}
