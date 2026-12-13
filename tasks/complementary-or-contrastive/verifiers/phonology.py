"""The cases' shared solver: reads a phonology problem as the student has it (a problem set copied into a text
file, or the words pasted into the message) and decides it with the student's rules.py."""

import json
import re
from pathlib import Path

from rules import BLANK, consistent_predictions, filled, minimal_pairs

CASES = Path(__file__).resolve().parent.parent / "use-cases"
NUMBERED = re.compile(r"^\s*\d+\.\s+(\S+)\s+'([^']+)'\s*$", re.M)
INLINE = re.compile(r"(\S+) '([^']+)'")


def from_problem_set(path, heading=None):
    """Read the examples, blanks and both sounds from the selected worksheet problem."""
    text = path.read_text(encoding="utf-8")
    if heading:
        text = text.split(heading, 1)[1].split("\nProblem ", 1)[0]
    sounds = re.findall(r"^\(a\) Are \[(.)\] and \[(.)\] in ", text, re.M)
    if len(sounds) != 1:
        raise ValueError(f"{path.name}: expected one pair of sounds in the selected problem")
    forms = [form for form, _gloss in NUMBERED.findall(text)]
    return [form for form in forms if BLANK not in form], [form for form in forms if BLANK in form], *sounds[0]


def from_prompt(case):
    """(shown words, held-out words with a _) as the case's message pastes them, each word followed by its 'gloss'."""
    prompt = json.loads((CASES / f"{case}.json").read_text(encoding="utf-8"))["prompt"]
    forms = [form.strip(",.:") for form, _gloss in INLINE.findall(prompt)]
    return [form for form in forms if BLANK not in form], [form for form in forms if BLANK in form]


def solve(shown, blanks, a, b):
    """The answer's lines, and every minimal pair (empty when the sounds are in complementary distribution)."""
    pairs = minimal_pairs(shown, a, b)
    if pairs:
        return ["Distribution: contrastive", f"Minimal pair: {pairs[0][0]} {pairs[0][1]}"], pairs
    lines = ["Distribution: complementary"]
    for form in blanks:
        predicted = consistent_predictions(shown, a, b, form)
        if len(predicted) != 1:
            raise ValueError(f"{form}: the shown words do not decide the blank ({sorted(predicted)})")
        lines.append(filled(form, predicted.pop()))
    return lines, pairs


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected, pairs):
    """Right when the answer is EXPECTED; for a contrastive problem, any minimal pair of the shown words, in either order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if pairs and len(lines) == 2 and lines[0] == expected[0] and lines[1].startswith("Minimal pair: "):
        words = tuple(lines[1].removeprefix("Minimal pair: ").split())
        if words in pairs or words[::-1] in pairs:
            return {"correct": True, "reason": f"contrastive, shown by the minimal pair {' '.join(words)}"}
        return {"correct": False, "reason": f"{lines[1]!r} is not a minimal pair of the shown words: {pairs!r}"}
    if lines != expected:
        wrong = next((got for got, want in zip(lines, expected) if got != want), None)
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}" + (f": {wrong!r} is wrong" if wrong else "")}
    return {"correct": True, "reason": "the distribution and every filled-in word are right"}
