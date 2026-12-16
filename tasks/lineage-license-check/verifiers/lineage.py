"""The ten cases' shared solver and check: walks a dataset's lineage in the manifest down to its sources, judges each
source's catalog license against the team's compatibility table for the license asked about, and checks the final
reply's answer (Allowed, Blocking and Credit lines), as the skill's rules and its Output format say."""

import csv
import json
import re
from pathlib import Path

import yaml

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return [{key.strip(): (value or "").strip() for key, value in row.items()} for row in csv.DictReader(handle)]


def sources_of(manifest, title):
    """Every source id the dataset with this title (or name) reaches, each once."""
    datasets = {entry["name"]: entry for entry in manifest["datasets"]}
    start = [entry["name"] for entry in manifest["datasets"] if title in (entry.get("title"), entry["name"])]
    if len(start) != 1:
        raise ValueError(f"no single dataset titled {title!r}")
    found, seen, stack = [], set(), start
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        for item in datasets[name].get("inputs") or []:
            if "dataset" in item:
                stack.append(item["dataset"])
            elif item["source"] not in found:
                found.append(item["source"])
    return found


def solve(case, manifest, catalog, table, title, target):
    """The answer's lines: Allowed, the Blocking lines and the Credit lines."""
    folder = FILES / case
    lineage = yaml.safe_load((folder / manifest).read_text(encoding="utf-8"))
    licenses = {row["id"]: row["license"] for row in read_csv(folder / catalog)}
    rows = {row["input license"]: row for row in read_csv(folder / table)}
    blocking, credit = [], []
    for source in sources_of(lineage, title):
        row = rows.get(licenses.get(source, ""))
        if row is None:
            blocking.append(source)
            continue
        if row[target].lower() != "yes":
            blocking.append(source)
        if row["credit required"].lower() == "yes":
            credit.append(source)
    return ([f"Allowed: {'no' if blocking else 'yes'}"]
            + [f"Blocking: {source}" for source in blocking or ["none"]]
            + [f"Credit: {source}" for source in credit or ["none"]])


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def parse(lines):
    """The answer's Allowed value and its Blocking and Credit sets, or a reason it breaks the Output format."""
    allowed, blocking, credit = [], [], []
    for line in lines:
        key, sep, value = line.partition(":")
        value = value.strip()
        if not sep or key.strip() not in ("Allowed", "Blocking", "Credit"):
            return None, f"the answer line {line!r} is not an Allowed, Blocking or Credit line"
        {"Allowed": allowed, "Blocking": blocking, "Credit": credit}[key.strip()].append(value)
    if len(allowed) != 1 or allowed[0].lower() not in ("yes", "no"):
        return None, f"the answer needs exactly one Allowed line of yes or no, not {allowed!r}"
    for name, values in (("Blocking", blocking), ("Credit", credit)):
        if not values:
            return None, f"the answer has no {name} line"
        if len(values) != len(set(values)):
            return None, f"a source appears twice in the {name} lines"
        if any(value.lower() == "none" for value in values) and len(values) > 1:
            return None, f"the {name} lines give none and sources together"
    clean = [{value for value in values if value.lower() != "none"} for values in (blocking, credit)]
    return (allowed[0].lower(), *clean), None


def check(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got, reason = parse(lines)
    if got is None:
        return {"correct": False, "reason": reason}
    want, _ = parse(expected_lines)
    for label, have, need in zip(("Allowed", "the blocking sources", "the sources to credit"), got, want):
        if have != need:
            if isinstance(need, set):
                missing, extra = sorted(need - have), sorted(have - need)
                return {"correct": False, "reason": f"{label} are wrong: missing {missing}, not expected {extra}"}
            return {"correct": False, "reason": f"Allowed is {need}, not {have}"}
    return {"correct": True, "reason": "the decision, the blocking sources and the credit list are right"}
