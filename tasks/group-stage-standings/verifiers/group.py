"""A group's teams and matches: the student's data.py types (Game, Group, the card points), read from a case's
teams.csv and results.csv instead of the bundled tournaments.

teams.csv has columns team and seed; results.csv has columns matchday, home, away, status (played or postponed),
home_goals, away_goals and each side's cards: home_yellow, home_second_yellow, home_red, home_yellow_red and the
same for away.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
CARD_KINDS = ("yellow", "second_yellow", "red", "yellow_red")
# Fair-play points per card of each kind, in CARD_KINDS order.
CARD_POINTS = (-1, -3, -4, -5)
PLAYED = "played"
POSTPONED = "postponed"


@dataclass(frozen=True)
class Game:
    id: str
    matchday: int
    home: str
    away: str
    status: str
    home_goals: int | None
    away_goals: int | None
    home_cards: tuple[int, int, int, int]
    away_cards: tuple[int, int, int, int]


@dataclass(frozen=True)
class Group:
    tournament: str
    letter: str
    seeds: dict[str, int]  # team -> seed, best seed first
    games: tuple[Game, ...]  # by matchday, then as listed


def read(case: str) -> Group:
    folder = FILES / case
    with (folder / "teams.csv").open(newline="", encoding="utf-8") as file:
        seeds = {row["team"]: int(row["seed"]) for row in csv.DictReader(file)}
    games = []
    with (folder / "results.csv").open(newline="", encoding="utf-8") as file:
        for n, row in enumerate(csv.DictReader(file), 1):
            played = row["status"] == PLAYED
            if row["status"] not in (PLAYED, POSTPONED):
                raise ValueError(f"unknown status {row['status']!r}")

            def cards(side):
                return tuple(int(row[f"{side}_{kind}"] or 0) for kind in CARD_KINDS)

            games.append(Game(
                str(n), int(row["matchday"]), row["home"], row["away"], row["status"],
                int(row["home_goals"]) if played else None, int(row["away_goals"]) if played else None,
                cards("home") if played else (0,) * 4, cards("away") if played else (0,) * 4,
            ))
    return Group(case, "", dict(sorted(seeds.items(), key=lambda item: item[1])), tuple(games))

