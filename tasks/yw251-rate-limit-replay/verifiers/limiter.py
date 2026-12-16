"""Deterministic token-bucket replay solver and checker for yw251-rate-limit-replay."""

from __future__ import annotations

import csv
import io
import json
import re
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def replay(case: str) -> dict:
    folder = FILES / case
    policies = json.loads((folder / "policies.json").read_text(encoding="utf-8"))
    default_tier = policies["default_tier"]
    exempt_routes = set(policies["exempt_routes"])
    route_costs = {k: Fraction(int(v)) for k, v in policies["route_costs"].items()}
    tiers = {
        name: (Fraction(int(cfg["capacity"])), Fraction(Decimal(str(cfg["refill_per_sec"]))))
        for name, cfg in policies["tiers"].items()
    }
    client_tiers = policies["client_tiers"]

    raw_lines = [line for line in (folder / "requests.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    indexed = [(idx, json.loads(line)) for idx, line in enumerate(raw_lines)]
    indexed.sort(key=lambda pair: (int(pair[1]["ts_ms"]), pair[0]))

    seen_ids: set[str] = set()
    buckets: dict[str, tuple[Fraction, int]] = {}
    counts = {"allowed": 0, "rejected": 0, "exempt": 0, "duplicate": 0}

    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["req_id", "client_id", "decision"])

    for _, req in indexed:
        rid = req["req_id"]
        cid = req["client_id"]
        ts = int(req["ts_ms"])
        route = req["route"]
        method = req["method"]

        if rid in seen_ids:
            decision = "duplicate"
        else:
            seen_ids.add(rid)
            if method.upper() == "OPTIONS" or route in exempt_routes:
                decision = "exempt"
            else:
                tier_name = client_tiers.get(cid, default_tier)
                cap, refill = tiers[tier_name]
                cost = route_costs.get(route, Fraction(1))
                if cid not in buckets:
                    tokens = cap
                else:
                    prev_tokens, prev_ts = buckets[cid]
                    elapsed = Fraction(ts - prev_ts, 1000)
                    tokens = min(cap, prev_tokens + elapsed * refill)
                if tokens >= cost:
                    decision = "allowed"
                    tokens -= cost
                else:
                    decision = "rejected"
                buckets[cid] = (tokens, ts)

        counts[decision] += 1
        writer.writerow([rid, cid, decision])

    answer = [
        f"Allowed: {counts['allowed']}",
        f"Rejected: {counts['rejected']}",
        f"Exempt: {counts['exempt']}",
        f"Duplicate: {counts['duplicate']}",
    ]
    return {"answer": answer, "files": {"decisions.csv": buf.getvalue()}}


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def csv_rows(text: str) -> list[list[str]]:
    return [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text)) if any(cell.strip() for cell in row)]


def check_replay(run, expected: dict) -> dict:
    got_lines = answer_lines(run)
    if got_lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want_lines = expected["answer"]
    for have, want in zip(got_lines, want_lines):
        if have != want:
            return {"correct": False, "reason": f"the answer has {have!r} where {want!r} belongs"}
    if len(got_lines) != len(want_lines):
        return {"correct": False, "reason": f"the answer has {len(got_lines)} lines, not {len(want_lines)}: {got_lines}"}

    path = Path(run) / "workspace" / "decisions.csv"
    if not path.is_file():
        return {"correct": False, "reason": "decisions.csv was not saved"}
    try:
        got_rows = csv_rows(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, csv.Error) as error:
        return {"correct": False, "reason": f"decisions.csv is not a readable CSV: {error}"}
    want_rows = csv_rows(expected["files"]["decisions.csv"])
    for have, want in zip(got_rows, want_rows):
        if have != want:
            return {"correct": False, "reason": f"decisions.csv has row {','.join(have)!r}, expected {','.join(want)!r}"}
    if len(got_rows) != len(want_rows):
        return {"correct": False, "reason": f"decisions.csv has {len(got_rows) - 1} requests, expected {len(want_rows) - 1}"}
    return {"correct": True, "reason": "decisions.csv and all four summary counts are right"}
