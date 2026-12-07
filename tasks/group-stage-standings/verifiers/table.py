"""A case's table, ranked by the student's standings.Table, and the check of a run's table."""

import json
import re
from pathlib import Path

from contract import Ruleset
from group import read
from standings import Table, counted


def answer(case: str, teams: list[str], ruleset: str, through_matchday: int | None = None) -> list[str]:
    """The skill's answer lines: one `position. team: points` line per team, in rank order. ``teams``: best seed
    first."""
    group = read(case, teams)
    last = max(game.matchday for game in group.games)
    table = Table(group, counted(group, last if through_matchday is None else through_matchday))
    order = table.fifa() if Ruleset(ruleset) is Ruleset.FIFA else table.uefa()
    return [f"{n}. {team}: {table.overall[team].points}" for n, team in enumerate(order, 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    lines = [re.sub(r"\s*:\s*", ": ", re.sub(r"\s+", " ", line)) for line in lines]
    for line, want in zip(lines, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the table is right"}
