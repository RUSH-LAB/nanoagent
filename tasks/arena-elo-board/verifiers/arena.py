"""What every arena-elo-board verifier shares: a case's vote export turned into the student's replay input
(elo.replay), its result written in SKILL.md's form, and the check of the final reply's last <answer> block."""

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path

from elo import replay

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass
class Battle:
    battle_id: str
    model_a: str
    model_b: str
    winner: str


@dataclass
class Record:
    initial_rating: float
    k_factor: float
    battles: list[Battle]


def leaderboard(export, initial_rating=1000.0, k_factor=32.0):
    """The answer's lines for the export at use-cases/files/<export>, replayed in time order."""
    with open(FILES / export, newline="", encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda row: row["timestamp"])
    battles = [Battle(row["battle_id"], row["model_a"], row["model_b"], row["winner"]) for row in rows]
    board, skipped = replay(Record(initial_rating, k_factor, battles))
    shown = [f"{row['rating']:.2f}" for row in board]
    # The replay ranks by exact rating, SKILL.md by rating to 2 decimals: the case must not tell them apart, and
    # no rating may sit so near a rounding boundary that another order of the same arithmetic rounds it otherwise.
    for (above, shown_above), (below, shown_below) in zip(zip(board, shown), zip(board[1:], shown[1:])):
        if above["rating"] != below["rating"] and shown_above == shown_below:
            raise ValueError(f"{above['model']} and {below['model']} differ only beyond 2 decimals")
    for row in board:
        if abs(row["rating"] * 100 % 1 - 0.5) < 1e-6:
            raise ValueError(f"{row['model']}'s rating {row['rating']!r} is too near a rounding boundary")
    lines = [f"{row['rank']}. {row['model']} {r} {row['wins']}-{row['losses']}-{row['ties']}" for row, r in zip(board, shown)]
    return [*lines, "Skipped: " + (", ".join(skipped) if skipped else "none")]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_leaderboard(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for got, want in zip(lines, expected):
        if got != want:
            return {"correct": False, "reason": f"the answer has {got!r} where {want!r} belongs"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}: {lines}"}
    return {"correct": True, "reason": "the leaderboard and the skipped battles are right"}
