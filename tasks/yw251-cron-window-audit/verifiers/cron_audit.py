"""Deterministic Vixie cron + maintenance blackout overlap solver for yw251-cron-window-audit."""

from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def parse_utc(text: str) -> datetime:
    return datetime.strptime(text.strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def parse_field(expr: str, lo: int, hi: int, is_dow: bool = False) -> set[int]:
    values: set[int] = set()
    for part in expr.split(","):
        if "/" in part:
            base, step_s = part.split("/", 1)
            step = int(step_s)
            if base == "*":
                start, end = lo, hi
            elif "-" in base:
                a_s, b_s = base.split("-", 1)
                start, end = int(a_s), int(b_s)
            else:
                start, end = int(base), hi
            for v in range(start, end + 1, step):
                values.add(0 if is_dow and v == 7 else v)
        elif part == "*":
            for v in range(lo, hi + 1):
                values.add(0 if is_dow and v == 7 else v)
        elif "-" in part:
            a_s, b_s = part.split("-", 1)
            for v in range(int(a_s), int(b_s) + 1):
                values.add(0 if is_dow and v == 7 else v)
        else:
            v = int(part)
            values.add(0 if is_dow and v == 7 else v)
    return values


def expand_cron(schedule: str, start: datetime, end: datetime) -> list[datetime]:
    f_min, f_hour, f_dom, f_mon, f_dow = schedule.strip().split()
    minutes = sorted(parse_field(f_min, 0, 59))
    hours = sorted(parse_field(f_hour, 0, 23))
    doms = parse_field(f_dom, 1, 31)
    months = parse_field(f_mon, 1, 12)
    dows = parse_field(f_dow, 0, 7, is_dow=True)
    dom_star = f_dom == "*"
    dow_star = f_dow == "*"

    fires: list[datetime] = []
    cur_day = datetime(start.year, start.month, start.day, tzinfo=timezone.utc)
    last_day = datetime(end.year, end.month, end.day, tzinfo=timezone.utc)
    while cur_day <= last_day:
        if cur_day.month in months:
            # Python weekday(): Mon=0..Sun=6 -> cron dow: Sun=0, Mon=1..Sat=6
            cron_dow = (cur_day.weekday() + 1) % 7
            dom_ok = cur_day.day in doms
            dow_ok = cron_dow in dows
            if dom_star and dow_star:
                day_ok = True
            elif dom_star:
                day_ok = dow_ok
            elif dow_star:
                day_ok = dom_ok
            else:
                day_ok = dom_ok or dow_ok
            if day_ok:
                for h in hours:
                    for m in minutes:
                        dt = datetime(cur_day.year, cur_day.month, cur_day.day, h, m, tzinfo=timezone.utc)
                        if start <= dt < end:
                            fires.append(dt)
        cur_day += timedelta(days=1)
    return fires


def audit_cron(case: str, audit_start_iso: str, audit_end_iso: str) -> list[str]:
    folder = FILES / case
    audit_start = parse_utc(audit_start_iso)
    audit_end = parse_utc(audit_end_iso)

    jobs = json.loads((folder / "jobs.json").read_text(encoding="utf-8"))["jobs"]
    windows: list[tuple[str, datetime, datetime]] = []
    with (folder / "blackouts.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            ws = parse_utc(row["start_utc"])
            we = parse_utc(row["end_utc"])
            if we > ws:
                windows.append((row["window_id"].strip(), ws, we))

    evaluated = 0
    conflicts: list[tuple[datetime, str, list[str]]] = []
    for job in jobs:
        if not job["enabled"] or job["allow_in_blackout"]:
            continue
        dur = timedelta(minutes=int(job["duration_minutes"]))
        fires = expand_cron(job["schedule"], audit_start, audit_end)
        evaluated += len(fires)
        for fire in fires:
            fire_end = fire + dur
            hit = sorted(wid for wid, ws, we in windows if fire < we and ws < fire_end)
            if hit:
                conflicts.append((fire, job["job_id"], hit))

    conflicts.sort(key=lambda item: (item[0], item[1]))
    lines = [f"Evaluated runs: {evaluated}"]
    if not conflicts:
        lines.append("Conflicts: none")
    else:
        for fire, jid, hits in conflicts:
            lines.append(f"{fire.strftime('%Y-%m-%dT%H:%M:%SZ')} {jid} {';'.join(hits)}")
    return lines


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_cron(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for have, want in zip(got, expected):
        if have != want:
            return {"correct": False, "reason": f"the answer has {have!r} where {want!r} belongs"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "evaluated run count and blackout conflicts are right"}
