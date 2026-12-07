"""Writes photo-editor's five cases (a sprite and its variant, 6x6 PNGs in the studio palette), the verifiers, and checks
that every plausible misreading of the edits gives a wrong answer in some case: python3 gen.py <repo>"""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/photo-editor"
sys.path.insert(0, str(TASK / "verifiers"))
import editor  # noqa: E402
import sprites  # noqa: E402

# Each case: sprite file, its rows, variant file, the edits that make it (the student's), prompt.
CASES = {
    "001": ("hero.png", ["KKYYKK", "KKYYKK", "KRRRRK", "YKRRKK", "KKRKRK", "KOKKOK"],
            "enemy.png", ["flip horizontal", "recolor R>P"],
            "I made enemy.png from hero.png in Aseprite a while ago and lost the steps. Our engine can rotate sprites in "
            "quarter turns, mirror them and swap palette colors. What do I apply to hero.png to get enemy.png?"),
    "002": ("key.png", ["KYYKKK", "YKKYKK", "KYYKKK", "KKYKKK", "KKYYKK", "KKYKKK"],
            "key_side.png", ["rotate 90"],
            "key_side.png is supposed to be key.png turned on its side. Which turn or flip gets me there from key.png? "
            "I'd rather transform it at runtime than ship a second sprite."),
    "003": ("potion.png", ["KKWWKK", "KKRBKK", "KRRBBK", "KRRRBK", "KBBRRK", "KKKKKK"],
            "potion_alt.png", ["rotate 180", "recolor R>B B>R"],
            "Our artist sent potion_alt.png as a variant of potion.png. Can you work out the transform and palette swap "
            "that turns potion.png into it, so I can do it in code?"),
    "004": ("leaf.png", ["GKKKKK", "GGKKKK", "GWGKKK", "GKKGKK", "GKKKKK", "KKKKKK"],
            "leaf_autumn.png", ["rotate 90", "flip horizontal", "recolor G>O"],
            "How do I get leaf_autumn.png from leaf.png with our engine's sprite ops (quarter turns, mirroring, palette "
            "swaps)? Both files are attached."),
    "005": ("mushroom.png", ["KRRRRK", "RRWRRR", "RRRRWR", "KKWWKK", "KKWWKK", "KKKKKK"],
            "mushroom_cave.png", ["flip vertical", "recolor R>G W>Y"],
            "mushroom_cave.png should just be mushroom.png transformed and recolored. Which steps reproduce it exactly? "
            "Pixel for pixel, I don't want to keep the extra file."),
}

VERIFIER = '''"""Use case {n} of photo-editor: the edits that make {variant} from {sprite}."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "{sprite}", "{variant}"
EXPECTED = expected_edits("{n}", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "{n}", SPRITE, VARIANT)
'''

for n, (sprite, rows, variant, edits, prompt) in CASES.items():
    assert len({tuple(editor.edited(rows, moves)) for moves in editor.MOVES}) == 8, f"case {n}: the sprite is symmetric"
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / sprite).write_bytes(sprites.write_png(rows))
    (folder / variant).write_bytes(sprites.write_png(editor.edited(rows, edits)))
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, sprite=sprite, variant=variant))
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {name: f"use-cases/files/{n}/{name}" for name in (sprite, variant)}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n")


# Misreadings: the agent finds edits under its own reading, which are then replayed as SKILL.md means them.
def turn(rows, quarter, ccw):
    for _ in range(quarter):
        rows = ["".join(c) for c in zip(*rows)][::-1] if ccw else ["".join(c) for c in zip(*reversed(rows))]
    return rows


def misapply(rows, edits, *, ccw=False, axes=False, sequential=False, reverse=False):
    for edit in (reversed(edits) if reverse else edits):
        words = edit.split()
        if words[0] == "rotate":
            rows = turn(rows, int(words[1]) // 90, ccw)
        elif words[0] == "flip":
            horizontal = (words[1] == "horizontal") != axes
            rows = [r[::-1] for r in rows] if horizontal else rows[::-1]
        else:
            for change in words[1:]:
                old, new = change.split(">")
                if sequential:
                    rows = [r.replace(old, new) for r in rows]
            if not sequential:
                table = dict(c.split(">") for c in words[1:])
                rows = ["".join(table.get(p, p) for p in r) for r in rows]
    return rows


def misread_answer(picture, target, **kw):
    """The shortest edits that make the target under the misreading (moves as the student lists them), or None."""
    for moves in editor.MOVES:
        moved = misapply(picture, moves, **kw)
        changes = editor._color_changes(moved, target)
        if changes is None:
            continue
        edits = moves + (["recolor " + " ".join(f"{o}>{w}" for o, w in changes.items())] if changes else [])
        if misapply(picture, edits, **kw) == target:
            return edits
    return None


MISTAKES = {"rotate read counterclockwise": {"ccw": True}, "flip axes swapped": {"axes": True},
            "recolor changes applied one after another": {"sequential": True},
            "edits listed last first": {"reverse": True}}
bad = False
for n, (sprite, rows, variant, edits, _) in CASES.items():
    target = editor.edited(rows, edits)
    print(n, sprites.expected_edits(n, sprite, variant))
for mistake, kw in MISTAKES.items():
    caught = []
    for n, (sprite, rows, variant, edits, _) in CASES.items():
        target = editor.edited(rows, edits)
        answer = misread_answer(rows, target, **kw)
        if answer is None or editor.edited(rows, answer) != target:
            caught.append(n)
    print(f"{mistake:42} {' '.join(caught) or 'NONE'}")
    bad |= not caught
sys.exit(1 if bad else 0)
