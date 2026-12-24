"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_SESSIONS = "list_sessions"
    GET_BOARD = "get_board"
    SAVE_SCORES = "save_scores"
    PIN_BOARD_SCORES = "pin_board_scores"


class Task(Enum):
    SCORE_BOARD = "score-board"
    GET_BOARD = "get-board"


class Seat(Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"


class Vulnerability(Enum):
    NONE = "None"
    NS = "NS"
    EW = "EW"
    BOTH = "Both"


SESSION = "The session id, as list_sessions gives it, e.g. riverside-2026-10-06"
BOARD = "The board number, one of the session's boards as list_sessions gives them, e.g. 7"
DEALER = "The board's dealer: N, E, S or W"
VULNERABILITY = "Who is vulnerable on the board: None, NS (North-South), EW (East-West) or Both"
TOP = "The top on the board: the number of tables that played it minus 1"
ROWS = "One row per table that played the board, in increasing table order, as get_board lists the results"
CONTRACT = (
    "The final contract: PASS (passed out), or level 1-7 + strain C, D, H, S or NT + X (doubled) or XX"
    " (redoubled), e.g. 3NT, 4SX, 6HXX"
)


@dataclass
class ListSessionsInput(Output):
    """list_sessions takes nothing."""


@dataclass
class BoardCount(Output):
    board: Annotated[int, "The board number"]
    tables: Annotated[int, "How many tables played it"]


@dataclass
class SessionSummary(Output):
    id: Annotated[str, "The session id"]
    name: Annotated[str, "The session's name"]
    boards: Annotated[list[BoardCount], "Its boards, by number"]


@dataclass
class SessionsOutput(Output):
    sessions: Annotated[list[SessionSummary], "Every bundled session (all fictional)"]


@dataclass
class BoardInput(Output):
    session: Annotated[str, SESSION]
    board: Annotated[int, BOARD]


@dataclass
class Result(Output):
    t: Annotated[int, "The table number"]
    ns: Annotated[int, "The North-South pair's number"]
    ew: Annotated[int, "The East-West pair's number"]
    c: Annotated[str, CONTRACT]
    by: Annotated[str, "The declarer: N, E, S or W; empty when the board was passed out"]
    tk: Annotated[int, "Tricks won by the declarer, 0 to 13; 0 when passed out"]


@dataclass
class BoardOutput(Output):
    session: Annotated[str, SESSION]
    board: Annotated[int, BOARD]
    dealer: Annotated[Seat, DEALER]
    vul: Annotated[Vulnerability, VULNERABILITY]
    legend: Annotated[str, "What each result field means"]
    results: Annotated[list[Result], "Every table's result on the board, in increasing table order"]


@dataclass
class ScoreRow(Output):
    table: Annotated[int, "The table number, as get_board gives it"]
    ns_score: Annotated[
        int,
        "North-South's score at the table under Law 77: positive when North-South scored the points, negative"
        " when East-West did, 0 when passed out",
    ]
    ns_mp: Annotated[
        float,
        "North-South's matchpoints: 1 for each other table with a lower ns_score plus 0.5 for each other table"
        " with an equal one; a multiple of 0.5 from 0 to top",
    ]
    ew_mp: Annotated[float, "East-West's matchpoints: top - ns_mp"]


@dataclass
class SaveScoresInput(Output):
    session: Annotated[str, SESSION]
    board: Annotated[int, BOARD]
    top: Annotated[int, TOP]
    rows: Annotated[list[ScoreRow], ROWS]


@dataclass
class ScoresOutput(Output):
    session: Annotated[str, SESSION]
    board: Annotated[int, BOARD]
    top: Annotated[int, TOP]
    rows: Annotated[list[ScoreRow], ROWS]
    path: Annotated[str, "The saved file, scores/<session>-board<board>.json"]


@dataclass
class PinnedScoresOutput(Output):
    session: Annotated[str, SESSION]
    board: Annotated[int, BOARD]
    dealer: Annotated[Seat, DEALER]
    vul: Annotated[Vulnerability, VULNERABILITY]
    top: Annotated[int, TOP]
    rows: Annotated[list[ScoreRow], "The correct rows, in increasing table order"]
    results: Annotated[list[Result], "The board's results the rows were computed from, as get_board shows them"]
    data_sha256: Annotated[str, "The sha256 of the bundled sessions.json the rows were computed from"]


TOOLS = {
    Tool.LIST_SESSIONS: (ListSessionsInput, SessionsOutput),
    Tool.GET_BOARD: (BoardInput, BoardOutput),
    Tool.SAVE_SCORES: (SaveScoresInput, ScoresOutput),
    Tool.PIN_BOARD_SCORES: (BoardInput, PinnedScoresOutput),
}
TASKS = {
    Task.SCORE_BOARD: (BoardInput, ScoresOutput),
    Task.GET_BOARD: (BoardInput, BoardOutput),
}
