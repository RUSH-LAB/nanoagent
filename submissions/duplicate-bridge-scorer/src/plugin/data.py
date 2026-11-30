"""The bundled sessions (src/plugin/data/sessions.json): loaded once, checked as they load."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

DATA = Path(__file__).with_name("data") / "sessions.json"
SEATS = ("N", "E", "S", "W")
# The 16-board cycle of vulnerability: board b has VULNERABILITY_CYCLE[(b - 1) % 16] and dealer SEATS[(b - 1) % 4].
VULNERABILITY_CYCLE = (
    "None", "NS", "EW", "Both", "NS", "EW", "Both", "None", "EW", "Both", "None", "NS", "Both", "None", "NS", "EW"
)  # fmt: skip
PASS = "PASS"
CONTRACT = re.compile(r"(?P<level>[1-7])(?P<strain>C|D|H|S|NT)(?P<doubling>X{0,2})")


@dataclass(frozen=True)
class Contract:
    level: int
    strain: str  # C, D, H, S or NT
    doubling: int  # 0 undoubled, 1 doubled (X), 2 redoubled (XX)


@dataclass(frozen=True)
class Play:
    """One table's result on a board."""

    table: int
    ns_pair: int
    ew_pair: int
    contract: str  # PASS, or as CONTRACT reads it
    declarer: str  # N, E, S or W; "" when passed out
    tricks: int  # won by the declarer; 0 when passed out


@dataclass(frozen=True)
class Board:
    session: str
    number: int
    dealer: str
    vulnerability: str
    plays: tuple[Play, ...]  # by table


@dataclass(frozen=True)
class Session:
    id: str
    name: str
    boards: dict[int, Board]  # by number


def data_sha256() -> str:
    return hashlib.sha256(DATA.read_bytes()).hexdigest()


def rotation(number: int) -> tuple[str, str]:
    """Board ``number``'s (dealer, vulnerability) in the standard 16-board cycle."""
    return SEATS[(number - 1) % 4], VULNERABILITY_CYCLE[(number - 1) % 16]


def read_contract(text: str) -> Contract | None:
    """A contract as level, strain and doubling; None when passed out. A malformed one raises."""
    if text == PASS:
        return None
    found = CONTRACT.fullmatch(text)
    if found is None:
        raise ValueError(f"contract {text!r} is not PASS or level 1-7 + C/D/H/S/NT + optional X or XX")
    return Contract(int(found["level"]), found["strain"], len(found["doubling"]))


def _play(raw: dict, where: str) -> Play:
    play = Play(raw["table"], raw["ns_pair"], raw["ew_pair"], raw["contract"], raw["declarer"], raw["tricks"])
    where = f"{where} table {play.table}"
    if not all(type(value) is int for value in (play.table, play.ns_pair, play.ew_pair, play.tricks)):
        raise ValueError(f"{where}: table, pairs and tricks must be integers")
    if read_contract(play.contract) is None:
        if (play.declarer, play.tricks) != ("", 0):
            raise ValueError(f"{where}: a passed-out board has no declarer and 0 tricks")
    elif play.declarer not in SEATS or not 0 <= play.tricks <= 13:
        raise ValueError(f"{where}: the declarer must be N, E, S or W and the tricks 0 to 13")
    return play


def _board(session: str, raw: dict) -> Board:
    where = f"{session} board {raw['board']}"
    if type(raw["board"]) is not int or raw["board"] < 1:
        raise ValueError(f"{where}: the board number must be a positive integer")
    if (raw["dealer"], raw["vulnerability"]) != rotation(raw["board"]):
        raise ValueError(f"{where}: dealer and vulnerability must be the standard rotation's, {rotation(raw['board'])}")
    plays = tuple(_play(result, where) for result in raw["results"])
    tables = [play.table for play in plays]
    if not plays or tables != sorted(set(tables)) or tables[0] < 1:
        raise ValueError(f"{where}: results must list different positive tables in increasing order")
    for side in ("ns_pair", "ew_pair"):
        pairs = [getattr(play, side) for play in plays]
        if len(set(pairs)) != len(pairs):
            raise ValueError(f"{where}: a pair plays the board twice")
    return Board(session, raw["board"], raw["dealer"], raw["vulnerability"], plays)


@cache
def sessions() -> dict[str, Session]:
    """Every bundled session by id, its data checked: the rotation, contracts, tables and pairs."""
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    found: dict[str, Session] = {}
    for entry in raw["sessions"]:
        boards = [_board(entry["id"], board) for board in entry["boards"]]
        numbers = [board.number for board in boards]
        if numbers != sorted(set(numbers)):
            raise ValueError(f"{entry['id']}: boards must have different numbers, in increasing order")
        found[entry["id"]] = Session(entry["id"], entry["name"], {board.number: board for board in boards})
    return found


def find_board(session: str, board: int) -> Board:
    """The board, or a ValueError naming what exists."""
    known = sessions()
    if session not in known:
        raise ValueError(f"unknown session {session!r}: one of {', '.join(sorted(known))}")
    boards = known[session].boards
    if board not in boards:
        raise ValueError(f"{session} has no board {board}: its boards are {min(boards)} to {max(boards)}")
    return boards[board]
