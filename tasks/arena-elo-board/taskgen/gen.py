"""Writes arena-elo-board's five vote exports from the student's case logs (src/plugin/cases.py), with realistic
ids, timestamps and voters. Run with the repo's .venv (cases.py imports contract, which needs slimconfig):
.venv/bin/python tasks/arena-elo-board/taskgen/gen.py <repo>"""

import csv
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/arena-elo-board"
sys.path.insert(0, str(REPO / "submissions/arena-elo-board/src"))
sys.path.insert(0, str(REPO / "submissions/arena-elo-board"))
from plugin.cases import SPECS  # noqa: E402

JUNK = {"draw": "", "model_c": "flagged"}  # the student's unknown votes, as an arena tool writes them


def records(number, start, rng, gap, extra=None):
    """The student's log as export rows: one hex id per student id, so a repeated id stays repeated.
    ``extra``: (after this line index, a line) to add to the log."""
    ids = {}
    rows = []
    t = start
    voters = [f"{rng.getrandbits(32):08x}" for _ in range(6)]
    lines = SPECS[number].log.strip().splitlines()
    if extra:
        lines.insert(extra[0] + 1, extra[1])
    for line in lines:
        sid, a, b, w = (x.strip() for x in line.split("|"))
        if sid not in ids:
            ids[sid] = f"{rng.getrandbits(48):012x}"
        t += timedelta(seconds=rng.randint(*gap))
        rows.append({"battle_id": ids[sid], "timestamp": t.strftime("%Y-%m-%d %H:%M:%S"), "model_a": a,
                     "model_b": b, "winner": JUNK.get(w, w), "voter": rng.choice(voters)})
    return rows


def write(case, name, rows):
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["battle_id", "timestamp", "model_a", "model_b", "winner", "voter"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


rng = random.Random(20250311)
write("001", "votes.csv", records(1, datetime(2025, 3, 10, 9, 12, 5), rng, (300, 3000)))
write("002", "small_models_votes.csv", records(2, datetime(2025, 3, 12, 13, 40, 11), rng, (200, 2400)))
# A battle whose first row had no vote comes back with one: still a repeat, so skipped.
write("003", "arena_export.csv",
      records(3, datetime(2025, 3, 13, 10, 2, 44), rng, (60, 1500), (7, "j03 | basil-13b | cedar-70b | model_b")))
rows4 = records(6, datetime(2025, 3, 14, 8, 30, 0), rng, (30, 900))
server = [rng.random() < 0.5 for _ in rows4]
# The two skipped rows, the repeated g07 (row 30) and the self-play g41 (row 37), on the second and first server,
# so that the file lists them in the other order than time.
server[30], server[37] = False, True
write("004", "all_votes.csv", [r for r, s in zip(rows4, server) if s] + [r for r, s in zip(rows4, server) if not s])
write("005", "pilot_votes.csv", records(5, datetime(2025, 3, 17, 15, 5, 30), rng, (100, 900)))
print("written")
