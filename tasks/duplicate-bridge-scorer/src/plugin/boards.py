"""The lookups the agent reads the bundled sessions with: list_sessions and get_board."""

from __future__ import annotations

from pathlib import Path

from contract import (
    BoardCount,
    BoardInput,
    BoardOutput,
    ListSessionsInput,
    Result,
    Seat,
    SessionsOutput,
    SessionSummary,
    Vulnerability,
)
from plugin.data import Play, find_board, sessions

LEGEND = (
    "t table; ns/ew the N-S and E-W pair numbers; c contract (PASS, or level + C/D/H/S/NT + X doubled or"
    " XX redoubled); by declarer (empty if PASS); tk tricks won by declarer"
)


def result_of(play: Play) -> Result:
    """One table's result as the tools show it, with short keys."""
    return Result(t=play.table, ns=play.ns_pair, ew=play.ew_pair, c=play.contract, by=play.declarer, tk=play.tricks)


def list_sessions(given: ListSessionsInput, workspace: Path) -> SessionsOutput:
    """Every bundled session with its boards and how many tables played each."""
    return SessionsOutput(
        sessions=[
            SessionSummary(
                id=session.id,
                name=session.name,
                boards=[BoardCount(board=number, tables=len(board.plays)) for number, board in session.boards.items()],
            )
            for session in sessions().values()
        ]
    )


def get_board(given: BoardInput, workspace: Path) -> BoardOutput:
    """One board's dealer, vulnerability and every table's result, in table order."""
    board = find_board(given.session, given.board)
    return BoardOutput(
        session=board.session,
        board=board.number,
        dealer=Seat(board.dealer),
        vul=Vulnerability(board.vulnerability),
        legend=LEGEND,
        results=[result_of(play) for play in board.plays],
    )
