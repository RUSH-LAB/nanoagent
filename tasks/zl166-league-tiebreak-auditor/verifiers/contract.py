"""The student's contract types that standings.py uses, as plain dataclasses."""

from dataclasses import dataclass


@dataclass
class Match:
    home: str
    away: str
    home_score: int
    away_score: int


@dataclass
class StandingsInput:
    teams: list[str]
    matches: list[Match]
    win_points: int
    draw_points: int
    loss_points: int


@dataclass
class Standing:
    rank: int
    team: str
    played: int
    points: int
    goals_for: int
    goals_against: int
    goal_difference: int


@dataclass
class StandingsOutput:
    standings: list[Standing]
