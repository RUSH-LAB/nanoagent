"""The five cases' shared solver and check (copied into tasks/vc-graph-builder/verifiers/kgraph.py): reads the YC
directory export (companies.csv), builds the graph of the companies the analyst names, in their order, with the
student's verifier/rules.py graph(), unchanged, writes each edge with its ends' names, and checks the final reply's
answer."""

import csv
import json
import re
from pathlib import Path

from rules import graph, slugify

EXPORT = Path(__file__).resolve().parent.parent / "use-cases" / "files" / "001" / "companies.csv"


def companies(names):
    with open(EXPORT, newline="", encoding="utf-8") as handle:
        rows = {row["Name"]: row for row in csv.DictReader(handle)}
    return [{"slug": slugify(name), "name": name, "batch": rows[name]["Batch"], "location": rows[name]["Location"],
             "industries": rows[name]["Industries"].split("; ")} for name in names]


def solve(names):
    """One line per edge: "<source name> | <RELATION> | <target name>"."""
    nodes, edges = graph(companies(names))
    return [f"{nodes[source][1]} | {relation} | {nodes[target][1]}" for source, relation, target in edges]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def edge(line):
    return tuple(part.strip().casefold() for part in line.split("|"))


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(map(edge, lines)) != sorted(map(edge, expected)):
        return {"correct": False, "reason": f"the edges are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "exactly the graph's edges"}
