"""Checks that every plausible mistake changes some ce52-pixel-layer-compositor case: python3 mutants.py <repo>."""

import importlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/ce52-pixel-layer-compositor"
sys.path.insert(0, str(TASK / "verifiers"))
import leds  # noqa: E402

FILES = {"001": "heart.svg", "002": "smiley.svg", "003": "sunset.svg", "004": "battery.svg", "005": "arrow.svg"}


def grid(path, *, reverse=False, black_clear=False, hidden=False, no_translate=False, drop_partial=False):
    root = ET.parse(path).getroot()
    rects = []
    for group in root.findall(f"{leds.SVG}g"):
        if "display:none" in (group.get("style") or "") and not hidden:
            continue
        dx, dy = (int(v) for v in re.fullmatch(r"translate\((-?\d+),(-?\d+)\)", group.get("transform", "translate(0,0)")).groups())
        if no_translate:
            dx = dy = 0
        for r in group.findall(f"{leds.SVG}rect"):
            x, y, w, h = (int(r.get(k)) for k in ("x", "y", "width", "height"))
            c = leds.LETTERS[re.search(r"fill:(#[0-9a-f]{6})", r.get("style")).group(1)]
            x, y = x + dx, y + dy
            if drop_partial and (x < 0 or y < 0 or x + w > 8 or y + h > 8):
                continue
            if black_clear and c == ".":
                continue
            rects.append((x, y, w, h, c))
    if reverse:
        rects.reverse()
    out = [["."] * 8 for _ in range(8)]
    for x, y, w, h, c in rects:
        for row in range(max(0, y), min(8, y + h)):
            for col in range(max(0, x), min(8, x + w)):
                out[row][col] = c
    return ["".join(row) for row in out]


MISTAKES = {"first in file on top": {"reverse": True}, "black as transparent": {"black_clear": True},
            "hidden layers drawn": {"hidden": True}, "translate ignored": {"no_translate": True},
            "rectangles running off the page dropped": {"drop_partial": True}}
bad = False
for n, name in FILES.items():
    assert grid(TASK / "use-cases/files" / n / name) == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, kw in MISTAKES.items():
    changed = [n for n, name in FILES.items() if grid(TASK / "use-cases/files" / n / name, **kw) != grid(TASK / "use-cases/files" / n / name)]
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
