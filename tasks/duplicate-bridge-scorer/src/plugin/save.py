"""save_scores: writes the agent's scores for a board to the workspace as they are given. It checks their
shape (every table once in table order, scores in tens, matchpoints in halves within 0..top) and computes
nothing: whether a score or a matchpoint is right is the verifier's."""

from __future__ import annotations

import json
import math
from pathlib import Path

from slimconfig import plain_output

from contract import SaveScoresInput, ScoresOutput
from plugin.data import find_board

FOLDER = "scores"
# No Law 77 score is larger: 13 down redoubled and vulnerable is 7600.
MAX_SCORE = 7600


def scores_path(session: str, board: int) -> str:
    """Where a board's scores are saved, relative to the workspace."""
    return f"{FOLDER}/{session}-board{board}.json"


def shape_problem(given: SaveScoresInput, tables: list[int]) -> str | None:
    """What is wrong with the rows' shape, or None. Nothing here judges a value right or wrong."""
    listed = [row.table for row in given.rows]
    if listed != tables:
        return f"rows must give tables {tables} once each, in that order, not {listed}"
    if given.top < 0:
        return f"top cannot be negative, not {given.top}"
    for row in given.rows:
        if row.ns_score % 10 or abs(row.ns_score) > MAX_SCORE:
            return (
                f"table {row.table}: ns_score {row.ns_score} is not a multiple of 10 from -{MAX_SCORE} to {MAX_SCORE}"
            )
        for name, points in (("ns_mp", row.ns_mp), ("ew_mp", row.ew_mp)):
            if not math.isfinite(points) or points * 2 != int(points * 2) or not 0 <= points <= given.top:
                return f"table {row.table}: {name} {points} must be a multiple of 0.5 from 0 to top {given.top}"
    return None


def save_scores(given: SaveScoresInput, workspace: Path) -> ScoresOutput:
    """Write the rows to scores/<session>-board<N>.json, replacing an earlier save, and return them with that path."""
    board = find_board(given.session, given.board)
    problem = shape_problem(given, [play.table for play in board.plays])
    if problem:
        raise ValueError(problem)
    relative = scores_path(given.session, given.board)
    root = workspace.resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError("the scores file must stay inside the plugin workspace")
    path.parent.mkdir(parents=True, exist_ok=True)
    saved = plain_output(given)
    path.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    return ScoresOutput(**{name: getattr(given, name) for name in saved}, path=relative)
