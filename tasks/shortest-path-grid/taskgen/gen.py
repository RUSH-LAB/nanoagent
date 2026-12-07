"""Writes each shortest-path-grid case's grid.txt from the student's bundled puzzles (src/plugin/puzzles.py) and
prints its start and target. Run from the repo root."""

import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "submissions/shortest-path-grid/src/plugin"))
from puzzles import PUZZLES  # noqa: E402

CHOSEN = {"001": "toll-gate", "002": "detour", "003": "walled-target", "004": "gen-8x8-dense-walls",
          "005": "gen-10x10-maze"}
for case, name in CHOSEN.items():
    folder = ROOT / "tasks/shortest-path-grid/use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    puzzle = PUZZLES[name]
    (folder / "grid.txt").write_text("".join(row + "\n" for row in puzzle["grid"]), encoding="utf-8")
    print(case, name, puzzle["start"], puzzle["target"])
