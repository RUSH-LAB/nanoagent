"""What every cinema-seat-map verifier shares: the seat map read from the screenshot, the seats SKILL.md's rules pick for
a party, and the reply's "Seats:" line checked against them."""

import json
import math
import re
from pathlib import Path

from PIL import Image

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
# The booking app's seat colors (RGB), as SKILL.md lists them.
STATES = {(76, 175, 80): "free", (97, 97, 97): "taken", (33, 150, 243): "wheelchair"}
# A seat is at least this many pixels wide and tall; the legend's color samples are smaller.
SEAT = 18


def components(image):
    """Each 4-connected group of seat-colored pixels of one color: (state, left, top, right, bottom)."""
    width, height = image.size
    pixels = image.load()
    seen = set()
    found = []
    for y in range(height):
        for x in range(width):
            state = STATES.get(pixels[x, y][:3])
            if state is None or (x, y) in seen:
                continue
            color, stack, box = pixels[x, y][:3], [(x, y)], [x, y, x, y]
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                box = [min(box[0], cx), min(box[1], cy), max(box[2], cx), max(box[3], cy)]
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in seen and pixels[nx, ny][:3] == color:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            found.append((state, *box))
    return found


def seat_map(path):
    """The rows from the front (A) back: each a list of sections split by aisles, each section the states of its seats
    left to right, as the screenshot shows them."""
    with Image.open(path) as image:
        seats = [c for c in components(image.convert("RGB")) if c[3] - c[1] + 1 >= SEAT and c[4] - c[2] + 1 >= SEAT]
    tops = sorted({c[2] for c in seats})
    rows = []
    for top in tops:
        row = sorted((c for c in seats if c[2] == top), key=lambda c: c[1])
        pitch = min(b[1] - a[1] for a, b in zip(row, row[1:])) if len(row) > 1 else 0
        sections = [[row[0][0]]]
        for before, seat in zip(row, row[1:]):
            if seat[1] - before[1] > 1.5 * pitch:
                sections.append([])
            sections[-1].append(seat[0])
        rows.append(sections)
    return rows


def blocks(rows, party):
    """Every allowed block: (row index, first seat number, last seat number), by SKILL.md's rules."""
    allowed = []
    for index, sections in enumerate(rows):
        number = 0
        for section in sections:
            for start in range(len(section) - party + 1):
                if all(state == "free" for state in section[start:start + party]):
                    left, right = 0, 0
                    while start - left - 1 >= 0 and section[start - left - 1] == "free":
                        left += 1
                    while start + party + right < len(section) and section[start + party + right] == "free":
                        right += 1
                    if left != 1 and right != 1:
                        allowed.append((index, number + start + 1, number + start + party))
            number += len(section)
    return allowed


def best(rows, party):
    """The seats to book, as "A1"-style names in ascending order, or None when no block is allowed."""
    allowed = blocks(rows, party)
    if not allowed:
        return None
    ideal = math.ceil(2 * len(rows) / 3) - 1
    centre = {index: (1 + sum(len(section) for section in sections)) / 2 for index, sections in enumerate(rows)}
    index, first, last = min(allowed, key=lambda b: (abs(b[0] - ideal), -b[0], abs((b[1] + b[2]) / 2 - centre[b[0]]), b[1]))
    letter = "ABCDEFGHJKLMNOPQRSTUVWXYZ"[index]
    return [f"{letter}{number}" for number in range(first, last + 1)]


def answer(case, name, party):
    """EXPECTED: the one "Seats: ..." line for the party on the case's screenshot."""
    picked = best(seat_map(FILES / case / name), party)
    return [f"Seats: {', '.join(picked) if picked else 'none'}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": "the seats the rules pick"}
