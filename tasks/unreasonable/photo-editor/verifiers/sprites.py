"""What every photo-editor verifier shares: the case's two PNG sprites read into the student's rows of color letters
(the palette SKILL.md gives), the student's editor.shortest as one right list of edits, written in SKILL.md's form
(recolors by color name), and the check of the final reply's answer: its edits, replayed with the student's
editor.edited on the sprite, must make the variant."""

import json
import re
import struct
import zlib
from pathlib import Path

from editor import COLORS, edited, shortest

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
PALETTE = {"K": (0x1A, 0x1C, 0x2C), "W": (0xF4, 0xF4, 0xF4), "R": (0xB1, 0x3E, 0x53), "G": (0x38, 0xB7, 0x64),
           "B": (0x3B, 0x5D, 0xC9), "Y": (0xFF, 0xCD, 0x75), "O": (0xEF, 0x7D, 0x57), "P": (0x5D, 0x27, 0x5D)}
LETTER = {rgb: letter for letter, rgb in PALETTE.items()}
NAME = {name: letter for letter, name in COLORS.items()}


def read_png(path):
    """An 8-bit RGB, non-interlaced PNG as rows of color letters; each scanline's filter must be 0 (none)."""
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")
    at, chunks = 8, {}
    while at < len(data):
        length, kind = struct.unpack(">I4s", data[at:at + 8])
        chunks.setdefault(kind, b"")
        chunks[kind] += data[at + 8:at + 8 + length]
        at += 12 + length
    width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
    if (depth, color, interlace) != (8, 2, 0):
        raise ValueError(f"{path} is not an 8-bit RGB non-interlaced PNG")
    raw, stride = zlib.decompress(chunks[b"IDAT"]), 1 + 3 * width
    rows = []
    for y in range(height):
        line = raw[y * stride:(y + 1) * stride]
        if line[0] != 0:
            raise ValueError(f"{path}: scanline filter {line[0]} is not modelled")
        rows.append("".join(LETTER[tuple(line[1 + 3 * x:4 + 3 * x])] for x in range(width)))
    return rows


def write_png(rows):
    """The PNG of rows of color letters, as read_png reads it."""
    raw = b"".join(b"\x00" + bytes(v for letter in row for v in PALETTE[letter]) for row in rows)

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    header = struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def sprites(case, sprite, variant):
    return read_png(FILES / case / sprite), read_png(FILES / case / variant)


def by_name(edit):
    """An edit as SKILL.md writes it ("recolor red>purple blue>white") in the student's letters ("recolor R>P B>W")."""
    words = re.sub(r"\s*>\s*", ">", edit).split()
    if words[:1] != ["recolor"]:
        return edit
    changes = [word.split(">") for word in words[1:]]
    if any(len(change) != 2 or not set(change) <= NAME.keys() for change in changes):
        raise ValueError(f"{edit!r}: a recolor names palette colors, like red>blue")
    return "recolor " + " ".join(f"{NAME[old]}>{NAME[new]}" for old, new in changes)


def expected_edits(case, sprite, variant):
    """The student's shortest edits from the sprite to the variant, recolors by color name."""
    picture, target = sprites(case, sprite, variant)
    found = shortest(picture, target)
    if not found:
        raise ValueError(f"case {case}: no edits make the variant")
    return [re.sub(r"([A-Z])>([A-Z])", lambda m: f"{COLORS[m[1]]}>{COLORS[m[2]]}", edit) for edit in found]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_edits(run, case, sprite, variant):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    picture, target = sprites(case, sprite, variant)
    try:
        rows = edited(picture, [by_name(line) for line in lines])
    except ValueError as error:
        return {"correct": False, "reason": f"the answer's edits cannot be applied: {error}"}
    if rows != target:
        return {"correct": False, "reason": f"the edits {lines} make {rows}, not the variant {target}"}
    return {"correct": True, "reason": f"the edits {lines} make the variant"}
