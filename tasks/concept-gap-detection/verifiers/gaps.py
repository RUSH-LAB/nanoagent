"""What every concept-gap-detection verifier checks: the final reply's last <answer> block holds one "a | b" line per
research gap, the two concept names in alphabetical order and the lines sorted, or only "none", as SKILL.md states.
The rules are the student's (rule.py, a copy of submissions/concept-gap-detection/src/plugin/rule.py), and gaps
follows its related_pairs and exact_gaps (src/plugin/bundle.py, src/plugin/exact.py), reading the case's
concepts.jsonl instead of the bundled corpus."""

import json
import re
from fractions import Fraction
from pathlib import Path

from rule import is_gap, nested, similar

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def load(path):
    """The concepts of a concepts.jsonl: (name, embedding, set of paper ids) each."""
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return [(row["concept"], row["embedding"], set(row["papers"])) for row in rows]


def gaps(path, min_papers, threshold, max_jaccard):
    """Every gap: two distinct frequent concepts that are similar, not nested, and whose papers' Jaccard is at most
    max_jaccard; each pair in alphabetical order, the pairs sorted."""
    threshold, max_jaccard = Fraction(threshold), Fraction(max_jaccard)
    chosen = [concept for concept in load(path) if len(concept[2]) >= min_papers]
    found = []
    for x, (name_i, vector_i, papers_i) in enumerate(chosen):
        for name_j, vector_j, papers_j in chosen[x + 1:]:
            dot = sum(u * v for u, v in zip(vector_i, vector_j))
            if not similar(dot, sum(u * u for u in vector_i), sum(v * v for v in vector_j), threshold):
                continue
            if nested(name_i, name_j):
                continue
            inter = len(papers_i & papers_j)
            union = len(papers_i) + len(papers_j) - inter
            if is_gap(inter, union, max_jaccard):
                found.append(tuple(sorted((name_i, name_j))))
    return sorted(found)


def answer(path, min_papers, threshold, max_jaccard):
    """EXPECTED: one "a | b" line per gap, or ["none"]."""
    return [f"{a} | {b}" for a, b in gaps(path, min_papers, threshold, max_jaccard)] or ["none"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, path, min_papers, threshold, max_jaccard):
    """Whether the answer's lines are exactly the gaps, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(path, min_papers, threshold, max_jaccard)
    got = [re.sub(r"\s*\|\s*", " | ", " ".join(line.split())) for line in lines]
    extra = [line for line in got if line not in want]
    if extra:
        return {"correct": False, "reason": f"the answer lists {extra[0]!r}, which is not a gap; the gaps are {want!r}"}
    missing = [line for line in want if line not in got]
    if missing:
        return {"correct": False, "reason": f"the answer misses {missing[0]!r}; the gaps are {want!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are not each once in sorted order: {got!r}, not {want!r}"}
    return {"correct": True, "reason": f"the answer is exactly the {len(want)} line(s) {want!r}"}
