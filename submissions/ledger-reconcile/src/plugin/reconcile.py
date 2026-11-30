"""The reconciliation rules, and the receipt a saved reconciliation leaves in the workspace.

The rules are what code can decide: every id exists and is used once (in one match, or listed as
unmatched), a match pays one or two entries and at most one bank line pays two, each bank line posts 0
to 3 days after each entry it pays, and its amount is the entries' total, or for a processor's payout the
total of each entry less the processor's fee. Which bank line is which entry is not a rule: that is the
model's judgment, and the verifier grades it.

A plugin process is one run. Its saved reconciliations go to ledger-reconcile/<run>/case-<n>.json, with
the run's token, the case's generator version and digest, and when it was saved, so the verifier can
tell this run's receipt from one an earlier run left in the same workspace.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
from datetime import UTC, date, datetime
from pathlib import Path

RECEIPT_DIR = "ledger-reconcile"
RECEIPT_FORMAT = 1
RUN = secrets.token_hex(8)  # this plugin process, i.e. this run
RUN_TOKEN = re.compile(r"[0-9a-f]{16}")
DATE_WINDOW = 3
MAX_ENTRIES = 2


def now() -> str:
    """The UTC time to the millisecond, YYYY-MM-DDTHH:MM:SS.mmmZ: fixed width, so text order is time order."""
    moment = datetime.now(UTC)
    return f"{moment:%Y-%m-%dT%H:%M:%S}.{moment.microsecond // 1000:03d}Z"


def day_number(text: str) -> int:
    return date.fromisoformat(text).toordinal()


def to_cents(amount: float) -> int:
    return round(amount * 100)


def dollars(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def fee(cents: int, points: int, fixed: int) -> int:
    return (cents * points + 5000) // 10000 + fixed


def problems(lines, entries, fees, matches, unmatched_bank, unmatched_books):
    """Every rule a reconciliation breaks, in a fixed order, each naming the ids it is about.

    lines: bank id -> (date, cents, processor or None); entries: entry id -> (date, cents);
    fees: processor -> (name, basis points, fixed cents); matches: [(bank id, [entry ids])].
    """
    found = []
    uses = {}
    for bank, paid in matches:
        uses[bank] = uses.get(bank, 0) + 1
        for entry in paid:
            uses[entry] = uses.get(entry, 0) + 1
    for item in unmatched_bank:
        uses[item] = uses.get(item, 0) + 1
    for item in unmatched_books:
        uses[item] = uses.get(item, 0) + 1
    for bank, paid in matches:
        if bank not in lines:
            found.append(f"{bank} is not a bank line of this case")
        found += [f"{entry} is not a book entry of this case" for entry in paid if entry not in entries]
    found += [f"{item} is not a bank line of this case" for item in unmatched_bank if item not in lines]
    found += [f"{item} is not a book entry of this case" for item in unmatched_books if item not in entries]
    found += [f"{item} is used {count} times; use each id once" for item, count in sorted(uses.items()) if count > 1]
    found += [f"{item} is in no match and not in unmatched_bank" for item in sorted(lines) if item not in uses]
    found += [f"{item} is in no match and not in unmatched_books" for item in sorted(entries) if item not in uses]
    splits = []
    for bank, paid in matches:
        if not 1 <= len(paid) <= MAX_ENTRIES:
            found.append(f"{bank}: a match pays one or two entries, not {len(paid)}")
        elif len(paid) == MAX_ENTRIES:
            splits.append(bank)
    if len(splits) > 1:
        found.append(f"{', '.join(splits)} each pay two entries; only one bank line in a case does")
    for bank, paid in matches:
        if bank not in lines or not paid or any(entry not in entries for entry in paid):
            continue
        when, cents, processor = lines[bank]
        for entry in paid:
            lag = day_number(when) - day_number(entries[entry][0])
            if not 0 <= lag <= DATE_WINDOW:
                found.append(
                    f"{bank} ({when}) cannot pay {entry} ({entries[entry][0]}): a bank line posts 0 to 3 days after"
                    " the entries it pays"
                )
        named = " + ".join(paid)
        if processor is None:
            total = sum(entries[entry][1] for entry in paid)
            if total != cents:
                verb = "is" if len(paid) == 1 else "total"
                found.append(f"{bank} is {dollars(cents)}, but {named} {verb} {dollars(total)}")
        else:
            name, points, fixed = fees[processor]
            total = sum(entries[entry][1] - fee(entries[entry][1], points, fixed) for entry in paid)
            if total != cents:
                rate = f"{points // 100}.{points % 100:02d}".rstrip("0").rstrip(".")
                found.append(
                    f"{bank} is a {name} payout of {dollars(cents)}, but {named} less {name}'s fee ({rate}% + "
                    f"${dollars(fixed)} each) come to {dollars(total)}"
                )
    return found


def canonical(value) -> str:
    """The one JSON text of ``value`` that its digest is taken over."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest(receipt: dict) -> str:
    return sha256_text(canonical(receipt))


def receipt_path(case: int) -> str:
    """This run's receipt for ``case``, relative to the workspace."""
    return f"{RECEIPT_DIR}/{RUN}/case-{case}.json"


def write_receipt(workspace: Path, case: int, receipt: dict) -> str:
    """Write ``receipt`` in one rename, so a reader never sees half of it; returns its relative path."""
    relative = receipt_path(case)
    target = workspace / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(f".{target.name}.{secrets.token_hex(4)}.tmp")
    temporary.write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, target)
    return relative


def runs_in(workspace: Path) -> list[str]:
    """The runs whose folders are in the workspace's ledger-reconcile/ folder."""
    folder = workspace / RECEIPT_DIR
    if not folder.is_dir():
        return []
    return sorted(path.name for path in folder.iterdir() if path.is_dir() and RUN_TOKEN.fullmatch(path.name))
