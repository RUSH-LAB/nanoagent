"""The student's index rules (src/plugin/rules.py), on the case's tools.json, written as answer lines, and the check
of the final reply's <answer> block."""

import json
import re
from collections import Counter
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
LONGEST = 100  # characters a summary may have
CUT = 99  # characters a cut summary keeps before "…"
NONE = "(no description)"
SENTENCE_END = re.compile(r"\. [A-Z]")


def collapse(text):
    """Rule 1: every run of whitespace becomes one space, then the ends are trimmed."""
    return " ".join(text.split())


def first_sentence(text):
    """Rule 2: up to and including the first period followed by a space and an uppercase letter."""
    found = SENTENCE_END.search(text)
    return text[: found.start() + 1] if found else text


def shortened(text):
    """Rule 3: the most whole words that fit in 99 characters, then "…", when the text is over 100."""
    if len(text) <= LONGEST:
        return text
    words = text.split(" ")
    if len(words[0]) > CUT:
        return words[0][:CUT] + "…"
    kept = words[0]
    for word in words[1:]:
        if len(kept) + 1 + len(word) > CUT:
            break
        kept += " " + word
    return kept + "…"


def summary(description):
    """Rules 1 to 4: a description's one-line summary."""
    text = collapse(description or "")
    return shortened(first_sentence(text)) if text else NONE


def duplicates(names):
    """Rule 5: each name more than one tool has, once, in rule-5 order."""
    return sorted((name for name, count in Counter(names).items() if count > 1), key=lambda name: (name.lower(), name))


def index(tools):
    """(valid, duplicates, entries) for ``tools``, (name, description) pairs: rules 5 and 6."""
    twice = duplicates([name for name, _ in tools])
    if twice:
        return False, twice, []
    ordered = sorted(tools, key=lambda tool: (tool[0].lower(), tool[0]))
    return True, [], [f"{name}: {summary(description)}" for name, description in ordered]


def expected(case, lists=("tools.json",)):
    """The index lines, or for a list with a repeated name, one Duplicate line per repeated name, of every tool in the
    case's tool lists (the starting files ``lists``) together."""
    tools = [tool for name in lists for tool in json.loads((CASES / case / name).read_text(encoding="utf-8"))]
    valid, twice, entries = index([(item["name"], item.get("description")) for item in tools])
    return entries if valid else [f"Duplicate: {name}" for name in twice]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>\n?(.*?)\n?</answer>", replies[-1], re.S) if replies else []
    return [line.rstrip() for line in found[-1].split("\n") if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected_lines, start=1):
        got = lines[number - 1] if number <= len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {number} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "every index line is right, in order"}
