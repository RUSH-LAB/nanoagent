"""A case's bar chart read from its SVG: each bar's value from its geometry against the y-axis (as the student's
src/plugin/chart.py render_svg draws it), the question answered as the student's _ask answers it, and the check of
the final reply's <answer> block."""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
SVG = "{http://www.w3.org/2000/svg}"


def read_chart(case, name):
    """[(category, value)] left to right: a bar's value is its height over the plot height times the axis maximum,
    the plot height running from the top gridline down to the bars' base."""
    root = ET.parse(CASES / case / name).getroot()
    bars = sorted(root.iter(f"{SVG}rect"), key=lambda rect: float(rect.get("x")))
    texts = list(root.iter(f"{SVG}text"))
    ticks = [int(text.text) for text in texts if text.get("text-anchor") == "end"]
    gridlines = sorted(float(line.get("y1")) for line in root.iter(f"{SVG}line") if line.get("stroke") == "#dddddd")
    base = float(bars[0].get("y")) + float(bars[0].get("height"))
    scale = max(ticks) / (base - gridlines[0])
    labels = sorted((float(text.get("x")), text.text) for text in texts if text.get("text-anchor") == "middle")
    return [(label, round(float(bar.get("height")) * scale)) for (_, label), bar in zip(labels, bars, strict=True)]


def answer(case, name, kind, targets=(), threshold=None):
    bars = read_chart(case, name)
    value = dict(bars)
    if kind == "value_of":
        return str(value[targets[0]])
    if kind == "difference":
        return str(value[targets[0]] - value[targets[1]])
    if kind == "count_above":
        return str(sum(each > threshold for _, each in bars))
    pick = max if kind.startswith("largest") else min
    label, each = pick(bars, key=lambda bar: bar[1])
    return str(each) if kind.endswith("_value") else label


def expected(case, name, kind, targets=(), threshold=None):
    return [f"Answer: {answer(case, name, kind, targets, threshold)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    want = expected_lines[0]
    if len(lines) != 1 or lines[0].casefold() != want.casefold():
        return {"correct": False, "reason": f"the answer is {lines!r}, expected {want!r}"}
    return {"correct": True, "reason": "the answer is right"}
