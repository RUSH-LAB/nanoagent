"""What every ce52-pixel-layer-compositor verifier shares: a case's Inkscape SVG turned into the student's scene
(visible layers' rectangles, bottom first, each moved by its layer's translate), painted by the student's
checks.expected_grid, written in SKILL.md's form, and the check of the final reply's last <answer> block."""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from checks import expected_grid

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
SVG = "{http://www.w3.org/2000/svg}"
INKSCAPE = "{http://www.inkscape.org/namespaces/inkscape}"
LETTERS = {"#ff0000": "R", "#00ff00": "G", "#0000ff": "B", "#ffff00": "Y", "#000000": "."}


def scene(path):
    """The student's scene: width, height and the visible rectangles in paint order (bottom first)."""
    root = ET.parse(path).getroot()
    _, _, width, height = (int(v) for v in root.get("viewBox").split())
    layers = []
    for group in root.findall(f"{SVG}g"):
        if group.get(f"{INKSCAPE}groupmode") != "layer" or "display:none" in (group.get("style") or ""):
            continue
        dx, dy = (int(v) for v in re.fullmatch(r"translate\((-?\d+),(-?\d+)\)", group.get("transform", "translate(0,0)")).groups())
        for rect in group.findall(f"{SVG}rect"):
            fill = re.search(r"fill:(#[0-9a-f]{6})", rect.get("style")).group(1)
            layers.append({"id": rect.get("id"), "x": int(rect.get("x")) + dx, "y": int(rect.get("y")) + dy,
                           "width": int(rect.get("width")), "height": int(rect.get("height")), "color": LETTERS[fill]})
    return {"width": width, "height": height, "layers": layers}


def leds(case_file):
    """The answer's lines: one per row of LEDs, top first, one letter per LED."""
    grid = expected_grid({"order": "forward", "background": "."}, scene(FILES / case_file))
    return ["".join(row) for row in grid]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_leds(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} rows, not {len(expected)}: {lines}"}
    for number, (got, want) in enumerate(zip(lines, expected), start=1):
        if got != want:
            return {"correct": False, "reason": f"row {number} is {got!r}, not {want!r}"}
    return {"correct": True, "reason": "every LED's colour is right"}
