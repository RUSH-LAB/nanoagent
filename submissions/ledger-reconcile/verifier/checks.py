"""Verdict shapes shared by the tool checks and the task check, and reading a receipt. Pure functions of
their arguments and the workspace's files."""

import json
from pathlib import Path

from . import rules

SHOWN = 10
RECEIPT_BYTES = 200_000  # a real receipt is about 2 KB


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def compact(value):
    """A value small enough for a verdict: lists cut to SHOWN entries."""
    if isinstance(value, list) and len(value) > SHOWN:
        return value[:SHOWN] + [f"... and {len(value) - SHOWN} more"]
    return value


def constraint(identifier, text, ok, expected=None, actual=None):
    """One row of details.constraints: ok is True (holds), False (fails) or None (not checked, because a
    gate before it failed)."""
    return {"id": identifier, "constraint": text, "ok": ok, "expected": compact(expected), "actual": compact(actual)}


def failed(constraints):
    return [item for item in constraints if item["ok"] is False]


def explain(row):
    """A failing row in one line: its id, what must hold, and what was found."""
    if isinstance(row["actual"], str):
        return f"{row['id']}: {row['constraint']}: {row['actual']}"
    return f"{row['id']}: {row['constraint']} (expected {shown(row['expected'])}, found {shown(row['actual'])})"


def shown(value):
    text = repr(value)
    return text if len(text) <= 80 else text[:77] + "..."


def plain_matches(matches):
    """A contract list of Match as sorted (bank, sorted entries) pairs."""
    return sorted((match.bank, sorted(match.entries)) for match in matches)


def receipt_problem(value):
    """What is wrong with a parsed receipt's shape; None when it is this plugin's receipt."""
    if not isinstance(value, dict) or set(value) != rules.RECEIPT_FIELDS:
        return "it is not a ledger-reconcile receipt (its fields differ)"
    if value["plugin"] != rules.RECEIPT_DIR or value["format"] != rules.RECEIPT_FORMAT:
        return "it is not a ledger-reconcile receipt of format 1"
    if not isinstance(value["run"], str) or not rules.RUN_TOKEN.fullmatch(value["run"]):
        return "its run is not a run token (16 hex digits)"
    for name in ("case", "generator"):
        if not isinstance(value[name], int) or isinstance(value[name], bool):
            return f"its {name} is not a whole number"
    if not isinstance(value["case_sha256"], str) or not rules.SHA256.fullmatch(value["case_sha256"]):
        return "its case_sha256 is not a SHA-256"
    if not isinstance(value["saved_at"], str) or not rules.STAMP.fullmatch(value["saved_at"]):
        return "its saved_at is not a UTC time to the millisecond"
    matches = value["matches"]
    if not isinstance(matches, list):
        return "its matches are not a list"
    for match in matches:
        if not isinstance(match, dict) or set(match) != {"bank", "entries"}:
            return "a match is not {bank, entries}"
        if not isinstance(match["bank"], str) or not isinstance(match["entries"], list):
            return "a match's bank is not an id or its entries are not a list"
        if not all(isinstance(entry, str) for entry in match["entries"]):
            return "a match's entries are not ids"
    for name in ("unmatched_bank", "unmatched_books"):
        if not isinstance(value[name], list) or not all(isinstance(item, str) for item in value[name]):
            return f"its {name} is not a list of ids"
    return None


def read_receipt(workspace, relative):
    """(the receipt at ``relative`` in the workspace, None) or (None, what is wrong with it)."""
    if not rules.RECEIPT_PATH.fullmatch(relative):
        return None, f"{shown(relative)} is not a receipt path, ledger-reconcile/<run>/case-<case>.json"
    path = Path(workspace) / relative
    if not path.is_file():
        return None, f"{relative} is not in the workspace"
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None, f"{relative} cannot be read as text"
    if len(text) > RECEIPT_BYTES:
        return None, f"{relative} is larger than any receipt"
    try:
        value = json.loads(text)
    except (ValueError, RecursionError):
        return None, f"{relative} is not JSON"
    problem = receipt_problem(value)
    if problem is not None:
        return None, f"{relative}: {problem}"
    return value, None


def receipt_reconciliation(receipt):
    """A receipt's reconciliation as problems() takes it."""
    matches = [(match["bank"], list(match["entries"])) for match in receipt["matches"]]
    return matches, list(receipt["unmatched_bank"]), list(receipt["unmatched_books"])


def counts_of(receipt):
    return {
        "matched": len(receipt["matches"]),
        "unmatched_bank": len(receipt["unmatched_bank"]),
        "unmatched_books": len(receipt["unmatched_books"]),
    }
