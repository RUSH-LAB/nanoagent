"""The shared solver, written from the skill's rules, and the shared check."""

import json
import re
from datetime import datetime
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
SCALE = ["New", "Good", "Fair", "Poor"]


def read(folder, name):
    return (folder / name).read_text(encoding="utf-8")


def day(text):
    return datetime.strptime(text.strip(), "%d %B %Y")


def report(folder, name):
    """(date, {item: (condition, installed or None)}, the cleanliness line)."""
    text = read(folder, name)
    date = day(re.search(r"^Date of inspection: (.+)$", text, re.M)[1])
    items = {}
    for found in re.finditer(r"^- (.+?): (New|Good|Fair|Poor)\b(?:.*?installed (\w+ \d{4}))?", text, re.M):
        items[found[1]] = (found[2], datetime.strptime(found[3], "%B %Y") if found[3] else None)
    return date, items, re.search(r"^Cleanliness: (.+)$", text, re.M)[1]


def judge(folder):
    start, before, clean_before = report(folder, "Check-in report.txt")
    end, after, clean_after = report(folder, "Check-out report.txt")
    months = (end.year - start.year) * 12 + end.month - start.month - (end.day < start.day)
    guide = read(folder, "Scheme guidance.txt")
    values = {m[1]: (int(m[2]), int(m[3])) for m in re.finditer(r"^(.+?): replacement £(\d+), lifespan (\d+) years$", guide, re.M)}
    cap = int(re.search(r"Cleaning cap: £(\d+)", guide)[1])
    emails = [read(folder, p.name) for p in sorted(folder.glob("Email *.txt"))]
    agreed, reported = set(), set()
    for mail in emails:
        sent = day(re.search(r"^Date: (.+)$", mail, re.M)[1])
        agreed |= set(re.findall(r"^Subject: Permission granted: (.+)$", mail, re.M))
        if sent < end:
            reported |= set(re.findall(r"^Subject: Fault report: (.+)$", mail, re.M))
    claims = re.findall(r"^\d+\. (.+?) - £(\d+) - ", read(folder, "Deductions from landlord.txt"), re.M)
    deposit = int(re.search(r"Deposit held: £(\d+)", read(folder, "Deductions from landlord.txt"))[1])
    lines, taken = [], 0
    for item, claimed in claims:
        claimed, owed = int(claimed), 0
        if item == "Cleaning":
            if "professionally cleaned" in clean_before.lower() and "not left clean" in clean_after.lower():
                owed = min(claimed, cap)
        elif item in before and item not in agreed and item not in reported:
            worse = SCALE.index(after[item][0]) - SCALE.index(before[item][0])
            if worse > 0 and not (worse == 1 and months >= 12):
                cost, life = values[item.split(" ")[-1].lower()]
                installed = before[item][1]
                age = ((end.year - installed.year) * 12 + end.month - installed.month) // 12
                owed = min(claimed, (2 * cost * max(life - age, 0) + life) // (2 * life))
        taken += owed
        lines.append(f"{item} | £{owed}")
    return [*lines, f"returned | £{deposit - taken}"]


def expected(case):
    return judge(FILES / case)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, wanted):
    given = answer_lines(run)
    if given is None:
        return {"correct": False, "reason": "the reply has no <answer> block"}

    def plain(line):
        return " ".join(line.replace(",", "").lower().split())

    for want, got in zip(wanted, given):
        if plain(want) != plain(got):
            return {"correct": False, "reason": f"expected {want!r}, got {got!r}"}
    if len(wanted) != len(given):
        return {"correct": False, "reason": f"expected {len(wanted)} lines, got {len(given)}"}
    return {"correct": True, "reason": f"all {len(wanted)} lines are right"}
