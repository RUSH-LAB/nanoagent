"""Compute and check point-in-time restores from the original recovery bundle."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

USE_CASES = Path(__file__).resolve().parents[1] / "use-cases"
MANIFEST = "recovery_manifest.json"
TICKETS = "tickets_restored.csv"
FIELDS = ("ticket_id", "subject", "status", "assignee")


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def manifest(outcome, target, snapshot=None, replayed=0, blocking_sequence=None, reason=None):
    return {
        "outcome": outcome,
        "target_sequence": target,
        "snapshot_path": snapshot["path"] if snapshot else None,
        "snapshot_sequence": int(snapshot["sequence"]) if snapshot else None,
        "replayed_transactions": replayed,
        "blocking_sequence": blocking_sequence,
        "reason": reason,
    }


def pick_snapshot(bundle, target):
    candidates = sorted(
        read_rows(bundle / "backup_catalog.csv"),
        key=lambda entry: (-int(entry["sequence"]), entry["path"]),
    )
    for snapshot in candidates:
        path = bundle / snapshot["path"]
        if int(snapshot["sequence"]) <= target and path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == snapshot["sha256"]:
            return snapshot
    return None


def restore(bundle, target):
    snapshot = pick_snapshot(bundle, target)
    if snapshot is None:
        return manifest("blocked", target, reason="no_verified_snapshot"), None

    start = int(snapshot["sequence"])
    commits = {}
    conflicts = set()
    for path in sorted((bundle / "journal").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            sequence = entry["sequence"]
            if entry["state"] == "committed" and start < sequence <= target:
                changes = entry["changes"]
                if sequence in commits and commits[sequence] != changes:
                    conflicts.add(sequence)
                commits[sequence] = changes

    needed = range(start + 1, target + 1)
    for sequence in needed:
        if sequence not in commits:
            return manifest("blocked", target, snapshot, blocking_sequence=sequence, reason="missing_commit"), None
        if sequence in conflicts:
            return manifest("blocked", target, snapshot, blocking_sequence=sequence, reason="conflicting_commit"), None

    tickets = {row["ticket_id"]: row for row in read_rows(bundle / snapshot["path"])}
    for sequence in needed:
        for change in commits[sequence]:
            ticket = change["ticket_id"]
            if change["op"] == "delete":
                tickets.pop(ticket, None)
            else:
                if change["op"] != "upsert":
                    raise ValueError(f"unknown journal operation {change['op']!r}")
                tickets[ticket] = {field: change[field] for field in FIELDS}

    rows = [tuple(tickets[ticket][field] for field in FIELDS) for ticket in sorted(tickets)]
    return manifest("restored", target, snapshot, replayed=len(needed)), rows


def expected_files(case):
    prompt = json.loads((USE_CASES / f"{case}.json").read_text(encoding="utf-8"))["prompt"]
    targets = re.findall(r"\b(?:sequence|commit) ([0-9]+)\b", prompt)
    if len(targets) != 1:
        raise ValueError(f"case {case} must mention exactly one numeric recovery cutoff")

    report, tickets = restore(USE_CASES / "files" / case, int(targets[0]))
    files = {MANIFEST: json.dumps(report, indent=2) + "\n"}
    if tickets is not None:
        output = io.StringIO()
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(tickets)
        files[TICKETS] = output.getvalue()
    return files


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate manifest keys")
    return result


def manifest_problem(text, expected):
    try:
        actual = json.loads(text, object_pairs_hook=unique_object)
    except (ValueError, RecursionError) as error:
        return f"{MANIFEST} is invalid JSON: {error}. Found {text.strip()!r}."
    if not isinstance(actual, dict):
        return f"{MANIFEST} must be a JSON object. Found {text.strip()!r}."
    for key in sorted(expected.keys() | actual.keys()):
        if key not in expected:
            return f"{MANIFEST} has unexpected key {key!r}. Found {text.strip()!r}."
        if key not in actual:
            return f"{MANIFEST} lacks {key!r}. Found {text.strip()!r}."
        if type(actual[key]) is not type(expected[key]) or actual[key] != expected[key]:
            return f"{MANIFEST} expected {key}={expected[key]!r}. Found {text.strip()!r}."
    return None


def csv_rows(text):
    rows = csv.reader(io.StringIO(text, newline=""), strict=True)
    return [row for row in rows if row]


def tickets_problem(text, expected):
    try:
        actual = csv_rows(text)
    except csv.Error as error:
        return f"{TICKETS} is invalid CSV: {error}. Found {text.strip()!r}."

    wanted = csv_rows(expected)
    for index, (left, right) in enumerate(zip(wanted, actual), start=1):
        if left != right:
            return f"{TICKETS} row {index} should be {left!r}. Found {text.strip()!r}."
    if len(actual) != len(wanted):
        return f"{TICKETS} expected {len(wanted)-1} ticket rows. Found {text.strip()!r}."
    return None


def check_files(run, expected):
    workspace = Path(run) / "workspace"
    outputs = {name: workspace / name for name in (MANIFEST, TICKETS)}
    if TICKETS not in expected and (outputs[TICKETS].exists() or outputs[TICKETS].is_symlink()):
        return {"correct": False, "reason": f"{TICKETS} must be absent for a blocked restore."}
    for name in expected:
        path = outputs[name]
        if path.is_symlink() or not path.is_file():
            return {"correct": False, "reason": f"Missing regular file {name}."}
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError):
            return {"correct": False, "reason": f"{name} must be readable UTF-8."}
        problem = manifest_problem(text, json.loads(expected[name])) if name == MANIFEST else tickets_problem(text, expected[name])
        if problem:
            return {"correct": False, "reason": problem}
    return {"correct": True, "reason": "Recovery outputs match the requested cutoff."}
