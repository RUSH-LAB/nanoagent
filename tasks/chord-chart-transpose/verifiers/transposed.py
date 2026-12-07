"""What every chord-chart-transpose verifier shares: a case's bar chart transposed by the student's chart.interval
and chart.transpose_chord (every chord in a bar line, and the key on the key line), written in SKILL.md's form, and
the check of the final reply's last <answer> block, line by line and word by word."""

import json
import re
from pathlib import Path

from chart import interval, transpose_chord

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
KEY = re.compile(r"Key: (\S+)")


def chord(symbol, key, target):
    """One chord symbol written in key, moved into target."""
    return transpose_chord(symbol, *interval(key, target))


def transpose_chart(case_file, target):
    """The answer's lines: the chart's nonblank lines, each as its words separated by one space, with every chord
    of a bar line (a line starting with |) moved, % kept, and the key line naming target."""
    lines = (FILES / case_file).read_text(encoding="utf-8").splitlines()
    key = next(KEY.search(line).group(1) for line in lines if KEY.search(line))
    out = []
    for line in lines:
        words = line.split()
        if not words:
            continue
        if line.startswith("|"):
            words = [word if word in ("|", "%") else chord(word, key, target) for word in words]
        elif KEY.search(line):
            words = [target if previous == "Key:" else word for previous, word in zip(["", *words], words)]
        out.append(" ".join(words))
    return out


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_chart(run, expected):
    """Each answer line must hold the expected line's words: spacing is free, also around the bar lines."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for number, (got, want) in enumerate(zip(lines, expected), start=1):
        if got.replace("|", " | ").split() != want.split():
            return {"correct": False, "reason": f"line {number} is {got!r}, not {want!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every chord is moved and spelled right"}
