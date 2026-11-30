"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    READ_BATTLES = "read_battles"
    APPLY_BATTLE = "apply_battle"
    BATTLE_RECORD = "battle_record"


class Task(Enum):
    RANK_ARENA = "rank-arena"


class Outcome(Enum):
    A_WINS = "a_wins"
    B_WINS = "b_wins"
    TIE = "tie"


# How many built-in cases there are: a case is numbered 1 to CASES.
CASES = 6

CASE = "The case's number, 1 to 6"
RATING = "A rating, as apply_battle returned it or the case's initial rating, never rounded"


@dataclass
class Battle(Output):
    battle_id: Annotated[str, "The record's id in the log"]
    model_a: Annotated[str, "The model shown as A"]
    model_b: Annotated[str, "The model shown as B"]
    winner: Annotated[str, "The vote as logged: model_a, model_b, tie, tie (bothbad), or something else"]


@dataclass
class Row(Output):
    rank: Annotated[int, "The row's place, 1 for the highest rating"]
    model: Annotated[str, "The model"]
    rating: Annotated[float, RATING]
    wins: Annotated[int, "Valid battles the model won"]
    losses: Annotated[int, "Valid battles the model lost"]
    ties: Annotated[int, "Valid battles that were a tie or a tie (bothbad)"]
    battles: Annotated[int, "Valid battles the model played"]


@dataclass
class CaseInput(Output):
    case: Annotated[int, CASE]


@dataclass
class BattlesOutput(Output):
    case: Annotated[int, CASE]
    initial_rating: Annotated[float, "The rating every model starts at"]
    k_factor: Annotated[float, "The K factor every update uses"]
    battles: Annotated[list[Battle], "The battle log, in the order the battles happened"]


@dataclass
class BattleInput(Output):
    rating_a: Annotated[float, "Model A's rating before the battle"]
    rating_b: Annotated[float, "Model B's rating before the battle"]
    outcome: Annotated[Outcome, "a_wins, b_wins or tie"]
    k_factor: Annotated[float, "The case's K factor"]


@dataclass
class BattleOutput(Output):
    expected_a: Annotated[float, "Model A's expected score, 1 / (1 + 10 ** ((rating_b - rating_a) / 400))"]
    new_rating_a: Annotated[float, "Model A's rating after the battle"]
    new_rating_b: Annotated[float, "Model B's rating after the battle"]


@dataclass
class LeaderboardOutput(Output):
    leaderboard: Annotated[list[Row], "Every model that played a valid battle, highest rating first"]
    skipped: Annotated[list[str], "The battle_id of every skipped record, in log order"]


TOOLS = {
    Tool.READ_BATTLES: (CaseInput, BattlesOutput),
    Tool.APPLY_BATTLE: (BattleInput, BattleOutput),
    Tool.BATTLE_RECORD: (CaseInput, BattlesOutput),
}
TASKS = {Task.RANK_ARENA: (CaseInput, LeaderboardOutput)}
