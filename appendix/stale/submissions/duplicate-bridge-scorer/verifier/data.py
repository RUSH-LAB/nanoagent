"""The bundled sessions as the verifier reads them, independently of src/: the file itself, read from the
plugin folder, the standard board rotation written out, and the views the tools must give of it."""

import hashlib
import json
from functools import cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "src" / "plugin" / "data" / "sessions.json"
# Boards 1 to 16 as (dealer, vulnerability); board 17 is board 1 again, and so on.
ROTATION = {
    1: ("N", "None"),
    2: ("E", "NS"),
    3: ("S", "EW"),
    4: ("W", "Both"),
    5: ("N", "NS"),
    6: ("E", "EW"),
    7: ("S", "Both"),
    8: ("W", "None"),
    9: ("N", "EW"),
    10: ("E", "Both"),
    11: ("S", "None"),
    12: ("W", "NS"),
    13: ("N", "Both"),
    14: ("E", "None"),
    15: ("S", "NS"),
    16: ("W", "EW"),
}


def rotation(number):
    """Board ``number``'s (dealer, vulnerability)."""
    return ROTATION[(number - 1) % 16 + 1]


@cache
def raw_bytes():
    return DATA.read_bytes()


def sha256():
    return hashlib.sha256(raw_bytes()).hexdigest()


def view(found):
    """A table's result as get_board must show it."""
    return {
        "t": found["table"],
        "ns": found["ns_pair"],
        "ew": found["ew_pair"],
        "c": found["contract"],
        "by": found["declarer"],
        "tk": found["tricks"],
    }


@cache
def sessions():
    """session id -> {"name", "boards": {number: {"dealer", "vul", "results": [view, ...] by table}}}."""
    found = {}
    for session in json.loads(raw_bytes().decode("utf-8"))["sessions"]:
        boards = {
            board["board"]: {
                "dealer": board["dealer"],
                "vul": board["vulnerability"],
                "results": sorted((view(one) for one in board["results"]), key=lambda one: one["t"]),
            }
            for board in session["boards"]
        }
        found[session["id"]] = {"name": session["name"], "boards": dict(sorted(boards.items()))}
    return found


def board(session, number):
    """The board's dealer, vulnerability and results, or None when the session or board is unknown."""
    found = sessions().get(session)
    return None if found is None else found["boards"].get(number)


def tables(found):
    return [one["t"] for one in found["results"]]


def input_problem(session, number):
    """Why a session and board cannot be scored, or None."""
    known = sessions()
    if session not in known:
        return f"unknown session {session!r}: one of {', '.join(sorted(known))}"
    numbers = list(known[session]["boards"])
    if number not in numbers:
        return f"{session} has no board {number}: its boards are {numbers[0]} to {numbers[-1]}"
    return None
