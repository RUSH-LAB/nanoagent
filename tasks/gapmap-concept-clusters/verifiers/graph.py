"""What every gapmap-concept-clusters verifier shares: a case's concept list and GapMap's similar-pairs export read
into the student's graph, clustered by the student's rules.clusters, written in SKILL.md's form, and the check of
the final reply's last <answer> block (clusters and members in any order)."""

import csv
import json
import re
from pathlib import Path

from rules import clusters, graph_problem

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def read_graph(case):
    """(concepts, edges) of use-cases/files/<case>/: concepts.txt one per line, similar_pairs.csv one row per pair."""
    concepts = sorted(line.strip() for line in (FILES / case / "concepts.txt").read_text(encoding="utf-8").splitlines()
                      if line.strip())
    with open(FILES / case / "similar_pairs.csv", newline="", encoding="utf-8") as f:
        edges = [{"a": row["concept_a"], "b": row["concept_b"], "score": int(row["similarity"])} for row in csv.DictReader(f)]
    edges.sort(key=lambda edge: (edge["a"], edge["b"], edge["score"]))
    problem = graph_problem(concepts, edges)
    if problem:
        raise ValueError(f"case {case}: {problem}")
    return concepts, edges


def cluster_lines(case, threshold):
    """The answer's lines: one cluster per line, its members joined by ", "."""
    concepts, edges = read_graph(case)
    return [", ".join(cluster["members"]) for cluster in clusters(concepts, edges, threshold)]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def as_sets(lines):
    return sorted(sorted(member.strip() for member in line.split(",")) for line in lines)


def check_clusters(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if as_sets(lines) != as_sets(expected):
        return {"correct": False, "reason": f"the clusters are {as_sets(lines)}, not {as_sets(expected)}"}
    return {"correct": True, "reason": "the clusters are right"}
