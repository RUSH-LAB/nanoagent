"""The shared solver and check of duplicate-bridge-scorer: a board's results, from the club's export or as the message
tells them, scored and matchpointed by the submission's code with the board's vulnerability from the rotation."""

import csv
import json
import re
from pathlib import Path

from bridge import Play, matchpoints, ns_score, rotation

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
LINE = re.compile(r"Table (\d+): (-?\d+), (\d+(?:\.\d+)?), (\d+(?:\.\d+)?)")


def number(value: float) -> str:
    return str(int(value)) if value == int(value) else str(value)


def lines(board: int, plays: list[Play]) -> list[str]:
    vulnerability = rotation(board)[1]
    scores = [ns_score(play, vulnerability) for play in plays]
    top = len(plays) - 1
    return [f"Table {play.table}: {score}, {number(points)}, {number(top - points)}"
            for play, score, points in zip(plays, scores, matchpoints(scores), strict=True)]


def from_export(case: str, export: str, board: int) -> list[str]:
    plays = []
    with (FILES / case / export).open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if int(row["Board"]) != board:
                continue
            contract, result = row["Contract"], row["Result"]
            tricks = 0 if contract == "PASS" else int(contract[0]) + 6 + (0 if result == "=" else int(result))
            plays.append(Play(int(row["Table"]), int(row["NS Pair"]), int(row["EW Pair"]), contract, row["By"], tricks))
    return lines(board, sorted(plays, key=lambda play: play.table))


def from_words(board: int, results: list[tuple[int, str, str, int]]) -> list[str]:
    return lines(board, [Play(table, 0, 0, contract, declarer, tricks) for table, contract, declarer, tricks in results])


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def values(line: str):
    match = LINE.fullmatch(line)
    return None if match is None else (int(match[1]), int(match[2]), float(match[3]), float(match[4]))


def check_scores(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, want in zip(got, expected):
        if values(line) != values(want):
            return {"correct": False, "reason": f"{line!r} should be {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not one per table ({len(expected)})"}
    return {"correct": True, "reason": "every table's score and matchpoints"}
