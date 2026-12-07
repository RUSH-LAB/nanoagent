"""Writes caption-writer's sprite PNGs, each pixel scaled to a square block, as a pixel editor exports them, and
prints each case's valid single-fact clues and how the misreadings overlap them. Run from the repo root with
.venv/bin/python."""

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "tasks/caption-writer/verifiers")
from search import report  # noqa: E402
from sprites import PALETTE  # noqa: E402

FILES = Path("tasks/caption-writer/use-cases/files")
# case: (scale, {file name: rows}), the clue's picture first.
CASES = {
    "001": (10, {"mushroom_a.png": ["WRRRRW", "RRWRRR", "RRRRWR", "WWYYWW", "WWYYWW", "WGGGGW"],
                 "mushroom_b.png": ["WRRRRW", "RWRRRR", "RRRWRR", "WWYYWW", "WWYYWW", "WGGGGW"]}),
    "002": (16, {"cat_night.png": ["KWWWWK", "KKWWKK", "KYKKYK", "KKKKKK", "WKPPKW", "WWKKWW"],
                 "cat_firefly.png": ["KWWWWK", "KKWWKK", "KYKKYK", "YKKKKK", "WKPPKW", "WWKKWW"]}),
    "003": (8, {"rocket_2.png": ["WWBBWW", "WBWWBW", "WBBBBW", "WBBBBW", "BBOOBB", "WOWWOW"],
                "rocket_3.png": ["WWBOWW", "WBWWBW", "WBBBBW", "WBBBOW", "BBOOBB", "WOWWOW"]}),
    "004": (12, {"heart_broken.png": ["WRRWRR", "RRRRRR", "RRRRRR", "WRRRRW", "WWRRWW", "WWWRWW"],
                 "heart_whole.png": ["WRRRRR", "RRRRRR", "RRRRRR", "WRRRRW", "WWRRWW", "WWWRWW"]}),
    "005": (20, {"tree_summer.png": ["WWGGWW", "WGGGGW", "GGGGGG", "WGGGGW", "WWOOWW", "WWOOWW"],
                 "tree_apple.png": ["WWGGWW", "WGGGGW", "GGGGGG", "OGGGGW", "WWORWW", "WWOOWW"]}),
}

for case, (scale, pictures) in CASES.items():
    folder = FILES / case
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in pictures.items():
        image = Image.new("RGB", (6, 6))
        image.putdata([PALETTE[letter] for row in rows for letter in row])
        image.resize((6 * scale, 6 * scale), Image.NEAREST).save(folder / name, optimize=True)
    first, second = pictures.values()
    print(case, end=" ")
    report(first, second)
