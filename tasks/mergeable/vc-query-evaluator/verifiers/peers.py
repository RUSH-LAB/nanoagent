"""What every vc-query-evaluator verifier checks: the final reply's last <answer> block lists every company in the
attached YC list that shares the asked relation with the given company (its batch, its location, or any of its
industries), kept only if it carries the asked industry tag when one is given, each with what it shares, then the
total, as SKILL.md states. The rule is the student's (submissions/vc-query-evaluator/verifier/rules.py, peers)."""

import csv
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def companies(case):
    """{name: {"batch": [batch], "location": [location], "industry": [industries]}} from the case's companies.csv."""
    with open(FILES / case / "companies.csv", newline="", encoding="utf-8") as handle:
        return {row["Name"]: {"batch": [row["Batch"]], "location": [row["Location"]],
                              "industry": [tag.strip() for tag in row["Industries"].split(";") if tag.strip()]}
                for row in csv.DictReader(handle)}


def peers(case, start, relation, tag=""):
    """The student's peers(): {peer name: sorted shared values}."""
    rows = companies(case)
    hubs = set(rows[start][relation])
    found = {name: sorted(hubs & set(row[relation])) for name, row in rows.items() if name != start}
    return {name: shared for name, shared in found.items() if shared and (not tag or tag in rows[name]["industry"])}


def answer(case, start, relation, tag=""):
    """EXPECTED: "<peer>: <shared>; <shared>" per peer by name, then "Total: N"."""
    found = peers(case, start, relation, tag)
    return [f"{name}: {'; '.join(shared)}" for name, shared in sorted(found.items(), key=lambda item: item[0].casefold())] + [
        f"Total: {len(found)}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def normal(line):
    """A peer line with its shared values in sorted order, or a total line, with single spaces."""
    name, colon, shared = " ".join(line.split()).partition(": ")
    if not colon or name == "Total":
        return " ".join(line.split())
    return f"{name}: {'; '.join(sorted(part.strip() for part in shared.split(';')))}"


def check_answer(run, expected):
    """Whether the answer holds exactly the peer lines (in any order, shared values in any order) and the total."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [normal(line) for line in lines]
    if sorted(got) != sorted(expected):
        return {"correct": False, "reason": f"the answer is {got!r}, not {expected!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
