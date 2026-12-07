"""The five cases' shared solver and check (copied into tasks/triage-similar-incidents/verifiers/similar.py): the past
incidents in the case's history whose summary has the highest Jaccard similarity over word 3-grams with the notes the
prompt quotes."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def phrases(text):
    """Every run of three words (lowercased runs of letters and digits); a shorter text is one phrase of all its words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + 3]) for i in range(len(words) - 2)} or {" ".join(words)}


def closest(case, notes):
    """One "Match: <id>" line per past incident with the highest similarity, ties all named."""
    history = [json.loads(line) for line in (FILES / case / "incident-history.jsonl").read_text().splitlines()]
    query = phrases(notes)
    similarity = {r["id"]: len(query & phrases(r["summary"])) / len(query | phrases(r["summary"])) for r in history}
    best = max(similarity.values())
    return [f"Match: {i}" for i in sorted(similarity) if similarity[i] == best]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(line.casefold() for line in lines) != sorted(line.casefold() for line in expected):
        return {"correct": False, "reason": f"the closest past incidents are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "exactly the closest past incidents"}
