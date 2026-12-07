"""A case's answer lines, computed by the student's rules.violations from the investor's limits and the proposed
allocation, and the check of a run's answer."""

import csv
import json
import re
from pathlib import Path

from rules import violations

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
UNIVERSE = ["NVTX", "ORBL", "QNTM", "HLXA", "MEDR", "PWRG", "SOLR"]


def proposal(case, name="proposal.csv"):
    """(holdings as (ticker, sector, weight), cash) of a proposal CSV whose CASH row is the cash weight."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    holdings = [(r["ticker"], r["sector"], float(r["weight"])) for r in rows if r["ticker"] != "CASH"]
    return holdings, sum(float(r["weight"]) for r in rows if r["ticker"] == "CASH")


def answer(max_position, max_sector, min_cash, allowed, holdings, cash):
    """`Compliant: yes|no`, then one `Violation: <rule> <subject>` line per violation, sorted."""
    found = violations({
        "profile": {"max_position": max_position, "max_sector": max_sector, "min_cash": min_cash, "allowed_tickers": allowed},
        "holdings": [{"ticker": t, "sector": s, "weight": w} for t, s, w in holdings],
        "cash": cash,
    })
    return [f"Compliant: {'no' if found else 'yes'}", *(f"Violation: {rule} {subject}" for rule, subject in found)]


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
    if got[:1] != expected[:1]:
        return {"correct": False, "reason": f"got {got[:1]}, expected {expected[0]!r}"}
    extra = sorted(set(got[1:]) - set(expected[1:]))
    missing = sorted(set(expected[1:]) - set(got[1:]))
    if extra or missing:
        return {"correct": False, "reason": f"got {extra[0]!r} that is not a violation" if extra else f"missing {missing[0]!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": "a violation is listed twice"}
    return {"correct": True, "reason": "the verdict and violations are right"}
