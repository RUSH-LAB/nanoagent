"""What every pc-claim-allocation verifier shares: the case's lines (from its CSV export, or the lines its PDF
statement was printed from) as cents, the student's Decimal allocation (verifier/allocation.py, copied below), and
the reply's one line per claim checked."""

import csv
import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def allocate(category, lines, deductible_cents, deductible_used_cents, coinsurance_bps, limit_cents):
    """(insurer cents, patient cents) for one claim; lines are (billed cents, allowed cents)."""
    allowed = sum(Decimal(line[1]) for line in lines)
    if category == "auto":  # the auto deductible is per event: earlier use does not reduce it, and no coinsurance
        deductible_used_cents, coinsurance_bps = 0, 0
    remaining = Decimal(deductible_cents) - Decimal(deductible_used_cents)
    if remaining < 0:
        remaining = Decimal(0)
    deductible = min(remaining, allowed)
    remainder = allowed - deductible
    coinsurance = (remainder * Decimal(coinsurance_bps) / Decimal(10000)).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    gross_insurer = remainder - coinsurance
    capped_insurer = min(gross_insurer, Decimal(limit_cents))
    return int(capped_insurer), int(allowed - capped_insurer)


def cents(text):
    whole, _, part = text.replace("$", "").replace(",", "").partition(".")
    return int(whole) * 100 + int((part + "00")[:2])


def money(amount):
    return f"{amount // 100}.{amount % 100:02d}"


def lines_of(case, name, claim=None):
    """(billed, allowed) cents of the rows in the case's file, only the claim's rows when it has a Claim column."""
    with (FILES / case / name).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [(cents(row["Billed"]), cents(row["Allowed"])) for row in rows if claim is None or row["Claim"] == claim]


def printed(rows):
    """(billed, allowed) cents of a statement's lines: (date, code, description, charge, allowed) as printed."""
    return [(cents(row[3]), cents(row[4])) for row in rows]


def answer(claims):
    """claims: [(claim id, category, lines, deductible, used, coinsurance bps, cap)] -> the answer lines."""
    out = []
    for claim_id, category, lines, deductible, used, bps, cap in claims:
        insurer, patient = allocate(category, lines, deductible, used, bps, cap)
        out.append(f"{claim_id}: insurer {money(insurer)}, patient {money(patient)}")
    return out


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every claim's split is right"}
