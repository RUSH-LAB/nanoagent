"""A case's answer lines, computed by the student's rules.normalize from each company's funding text and batch,
and the check of a run's answer."""

import csv
import json
import re
from pathlib import Path

from rules import normalize

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
ROUND = {"pre-seed": "pre-seed", "seed": "seed", "series-a": "Series A", "series-b": "Series B",
         "series-c": "Series C", "series-d": "Series D", "unknown": "round unknown"}


def sheet(case, name):
    """(company, funding text, batch) rows of a tracking sheet export."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [(r["Company"], r["Last round"], r["YC batch"]) for r in csv.DictReader(file)]


def answer(records):
    """`Company: $amount, round, Season Year` per company in the given order (`undisclosed` for no amount), then
    `Total: $sum` and `Undisclosed: count`."""
    lines, total, hidden = [], 0, 0
    for company, funding, batch in records:
        found = normalize({"company": company, "funding": funding, "batch": batch})
        if found["disclosed"]:
            total += found["funding_usd"]
            amount = f"${found['funding_usd']:,}"
        else:
            hidden += 1
            amount = "undisclosed"
        lines.append(f"{company}: {amount}, {ROUND[found['stage']]}, {found['season']} {found['year']}")
    return [*lines, f"Total: ${total:,}", f"Undisclosed: {hidden}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def tidy(line):
    return re.sub(r"\s+", " ", re.sub(r"\s*,\s+", ", ", re.sub(r"\s*:\s*", ": ", line, count=1)))


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [tidy(line) for line in got]
    for line, want in zip(got, expected):
        if line.lower() != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every company's amount, round and batch, and the totals, are right"}
