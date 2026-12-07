"""What every gap-backtest verifier checks: the final reply's last <answer> block holds "Gaps: N", the number of gaps
by the cutoff year, then one "a | b" line per gap that emerged after it, sorted, or "none", as SKILL.md states. The
rules are the student's (rule.py, a copy of submissions/gap-backtest/src/plugin/rule.py), and emerged follows its
gaps_in_range, together and exact_emerged_gaps (src/plugin/bundle.py, src/plugin/exact.py), reading the case's
concepts.jsonl and papers.csv instead of the bundled corpus."""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

from rule import frequent, is_gap, nested, similar

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def load(folder):
    """The concepts of concepts.jsonl, (name, embedding, paper ids) each, and each paper's year from papers.csv."""
    with open(Path(folder) / "papers.csv", newline="", encoding="utf-8") as handle:
        years = {row["paper_id"]: int(row["year"]) for row in csv.DictReader(handle)}
    rows = [json.loads(line) for line in (Path(folder) / "concepts.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    return [(row["concept"], row["embedding"], set(row["papers"])) for row in rows], years


def emerged(folder, cutoff, min_papers, threshold, max_jaccard, min_growth):
    """(how many gaps there were from the first year to the cutoff, the gaps whose two concepts share at least
    min_growth papers from the year after the cutoff to the last year), each gap in alphabetical order."""
    concepts, years = load(folder)
    threshold, max_jaccard = Fraction(threshold), Fraction(max_jaccard)
    first, last = min(years.values()), max(years.values())
    before = [{p for p in papers if first <= years[p] <= cutoff} for _, _, papers in concepts]
    gaps = []
    for i, (name_i, vector_i, _) in enumerate(concepts):
        for j in range(i + 1, len(concepts)):
            name_j, vector_j, _ = concepts[j]
            dot = sum(u * v for u, v in zip(vector_i, vector_j))
            if not similar(dot, sum(u * u for u in vector_i), sum(v * v for v in vector_j), threshold) or nested(name_i, name_j):
                continue
            if not (frequent(len(before[i]), min_papers) and frequent(len(before[j]), min_papers)):
                continue
            inter = len(before[i] & before[j])
            if is_gap(inter, len(before[i]) + len(before[j]) - inter, max_jaccard):
                gaps.append((i, j))
    grown = []
    for i, j in gaps:
        later = {p for p in concepts[i][2] if cutoff + 1 <= years[p] <= last} & concepts[j][2]
        if len(later) >= min_growth:
            grown.append(tuple(sorted((concepts[i][0], concepts[j][0]))))
    return len(gaps), sorted(grown)


def answer(folder, *settings):
    """EXPECTED: "Gaps: N", then one "a | b" line per emerged gap, or "none"."""
    count, grown = emerged(folder, *settings)
    return [f"Gaps: {count}", *([f"{a} | {b}" for a, b in grown] or ["none"])]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, folder, *settings):
    """Whether the answer's lines are exactly the gap count and the emerged gaps, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(folder, *settings)
    got = [re.sub(r"\s*\|\s*", " | ", " ".join(line.split())) for line in lines]
    if got[:1] != want[:1]:
        return {"correct": False, "reason": f"the first line is {got[:1]!r}, not {want[:1]!r}"}
    extra = [line for line in got[1:] if line not in want[1:]]
    if extra:
        return {"correct": False, "reason": f"the answer lists {extra[0]!r}, which did not emerge; the answer is {want!r}"}
    missing = [line for line in want[1:] if line not in got[1:]]
    if missing:
        return {"correct": False, "reason": f"the answer misses {missing[0]!r}; the answer is {want!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are not each once in sorted order: {got!r}, not {want!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
