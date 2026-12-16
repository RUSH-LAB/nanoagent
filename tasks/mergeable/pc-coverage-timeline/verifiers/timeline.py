"""A case's answer lines, computed by the student's resolve_coverage from the case's policy admin exports, and the
check of a run's answer.

policy_versions.csv: policy, line (health or auto), version, effective_from, effective_to (exclusive; empty for
none), deductible, coinsurance_pct, limit (dollars). endorsements.csv: endorsement, policy, line, effective_from,
effective_to, field (deductible, coinsurance_pct or limit), new_value; an endorsement changing several terms has a
row per term. claims.csv: claim, policy, line, loss_date.
"""

import csv
import json
import re
from decimal import Decimal
from pathlib import Path

from contract import (Category, ClaimEvent, CoverageInput, Endorsement, PolicyVersion, ResolutionStatus, TermField,
                      TermOverride, Terms)
from coverage import resolve_coverage

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
FIELDS = {"deductible": TermField.DEDUCTIBLE, "coinsurance_pct": TermField.COINSURANCE, "limit": TermField.LIMIT}
NAMES = {TermField.DEDUCTIBLE: "deductible", TermField.COINSURANCE: "coinsurance", TermField.LIMIT: "limit"}


def cents(dollars):
    return int(Decimal(dollars) * 100)


def bps(percent):
    return int(Decimal(percent) * 100)


def value_of(field, text):
    return bps(text) if field is TermField.COINSURANCE else cents(text)


def read(case, name):
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def coverage_input(case):
    policies = [PolicyVersion(r["policy"], r["version"], Category(r["line"]), r["effective_from"], r["effective_to"] or None,
                              Terms(cents(r["deductible"]), bps(r["coinsurance_pct"]), cents(r["limit"])))
                for r in read(case, "policy_versions.csv")]
    endorsements = {}
    for r in read(case, "endorsements.csv"):
        found = endorsements.setdefault(r["endorsement"], Endorsement(
            r["endorsement"], r["policy"], Category(r["line"]), r["effective_from"], r["effective_to"] or None, []))
        field = FIELDS[r["field"]]
        found.overrides.append(TermOverride(field, value_of(field, r["new_value"])))
    claims = [ClaimEvent(r["claim"], r["policy"], Category(r["line"]), r["loss_date"]) for r in read(case, "claims.csv")]
    return CoverageInput(policies, list(endorsements.values()), claims)


def money(value):
    return f"${value // 100:,}.{value % 100:02d}"


def percent(value):
    return f"{Decimal(value) / 100:g}%"


def answer(case):
    """One line per claim, in the claims file's order."""
    lines = []
    for r in resolve_coverage(coverage_input(case), None).resolutions:
        if r.status is ResolutionStatus.MISSING:
            text = "no coverage"
        elif r.status is ResolutionStatus.OVERLAP:
            text = f"overlapping versions {', '.join(r.candidate_version_ids)}"
        elif r.status is ResolutionStatus.ENDORSEMENT_CONFLICT:
            text = f"conflicting endorsements on {', '.join(NAMES[f] for f in r.conflicting_fields)}"
        else:
            t = r.terms
            text = (f"{r.version_id}, deductible {money(t.deductible_cents)}, coinsurance {percent(t.coinsurance_bps)},"
                    f" limit {money(t.limit_cents)}")
        lines.append(f"{r.claim_id}: {text}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", line) for line in got]
    for line, want in zip(got, expected):
        if line.lower() != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every claim's coverage is right"}
