"""What every pubmed-full-text-available verifier shares: the papers of the person's list, the student's
select_papers (its src/plugin/select.py, here selection.py) run on PubMed's answers to its own queries (saved in
pubmed.py), its free-full-text papers as the answer's lines, and the check of the final reply's answer."""

import json
import re
from pathlib import Path

from contract import FullTextInput, Paper, PaperKind
from pubmed import Saved
from selection import select_papers

NONE = "None"


def line(paper):
    return f"{paper.kind.value.upper()} {paper.value}"


def free(papers):
    """The answer's lines: each paper on the list with free full text in PubMed, once, in the list's order."""
    given = FullTextInput(papers=[Paper(kind=PaperKind(kind), value=value) for kind, value in papers])
    output, _ = select_papers(given, Saved())
    return [line(paper) for paper in output.available] or [NONE]


def key(text):
    """A line compared as SKILL.md allows: the label in any case, a DOI in any case."""
    label, _, value = text.partition(" ")
    return (label.upper(), value.strip().casefold() if label.upper() == "DOI" else value.strip())


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_free(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if [key(text) for text in lines] != [key(text) for text in expected]:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected}"}
    return {"correct": True, "reason": f"the answer is {lines}"}
