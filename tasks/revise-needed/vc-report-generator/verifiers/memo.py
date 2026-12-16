"""The five cases' shared solver and check (copied into tasks/vc-report-generator/verifiers/memo.py): reads the YC
directory export (companies.csv), finds the company's competitors with tags() and competitors() copied unchanged from
the student's src/plugin/memo.py, scores it with the student's verifier/rules.py score(), and checks the final reply's
answer."""

import csv
import json
import re
from functools import cache
from pathlib import Path

from rules import score

EXPORT = Path(__file__).resolve().parent.parent / "use-cases" / "files" / "001" / "companies.csv"
WORDS = {"INVEST": "invest", "FURTHER_DD": "further diligence", "PASS": "pass"}


@cache
def directory():
    with open(EXPORT, newline="", encoding="utf-8") as handle:
        return {row["Name"]: {"name": row["Name"], "batch": row["Batch"], "industries": row["Industries"].split("; ")}
                for row in csv.DictReader(handle)}


# Copied unchanged from the student's src/plugin/memo.py.
def tags(company: dict) -> tuple[str, str]:
    return company["industries"][0], company["industries"][1] if len(company["industries"]) > 1 else ""


def competitors(company: dict) -> list[str]:
    own = tags(company)
    if own[1]:
        return sorted(c["name"] for c in directory().values() if c is not company and tags(c)[1] == own[1])
    return sorted(c["name"] for c in directory().values() if c is not company and tags(c) == own)


def solve(name, as_of_year):
    company = directory()[name]
    rivals = competitors(company)
    years = as_of_year - int(company["batch"].split()[-1])
    hundredths, recommendation = score(len(rivals), years, bool(tags(company)[1]))
    return ["Competitors: " + (", ".join(rivals) or "none"), f"Risk score: {hundredths / 100:.2f}",
            f"Recommendation: {WORDS[recommendation]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def fields(lines):
    out = {}
    for line in lines:
        label, _, value = line.partition(":")
        label, value = label.strip().casefold(), value.strip().casefold()
        out[label] = (frozenset(v.strip() for v in value.split(",")) - {"none"} if label == "competitors" else value)
    return out, len(lines)


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if fields(lines) != fields(expected):
        return {"correct": False, "reason": f"the memo's facts are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "the competitors, risk score and recommendation are right"}
