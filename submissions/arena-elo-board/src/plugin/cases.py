"""The built-in cases: battle logs written out here, so a case is the same on every run."""

from __future__ import annotations

from dataclasses import dataclass

from contract import CASES, Battle, BattlesOutput


@dataclass(frozen=True)
class CaseSpec:
    initial_rating: float
    k_factor: float
    log: str  # one record per line: battle_id | model_a | model_b | winner
    tests: str  # what the case is there to test


CLEAN = """
b01 | aurora-7b | basil-13b | model_a
b02 | cedar-70b | dune-8x7b | model_b
b03 | aurora-7b | cedar-70b | model_b
b04 | basil-13b | dune-8x7b | model_a
b05 | cedar-70b | basil-13b | model_a
b06 | dune-8x7b | aurora-7b | model_a
b07 | aurora-7b | basil-13b | model_b
b08 | cedar-70b | dune-8x7b | model_a
"""

SPECS = {
    1: CaseSpec(1000.0, 32.0, CLEAN, "a small clean log: wins and losses only"),
    2: CaseSpec(
        1200.0,
        24.0,
        """
t01 | aurora-7b | basil-13b | tie
t02 | cedar-70b | aurora-7b | model_a
t03 | basil-13b | dune-8x7b | tie (bothbad)
t04 | dune-8x7b | cedar-70b | model_b
t05 | aurora-7b | dune-8x7b | model_a
t06 | basil-13b | cedar-70b | tie
t07 | cedar-70b | dune-8x7b | tie (bothbad)
t08 | basil-13b | aurora-7b | model_a
t09 | dune-8x7b | aurora-7b | tie
t10 | cedar-70b | basil-13b | model_b
""",
        "ties and ties (bothbad), with a K factor and initial rating of its own",
    ),
    3: CaseSpec(
        1000.0,
        32.0,
        """
j01 | aurora-7b | basil-13b | model_a
j02 | cedar-70b | cedar-70b | model_a
j03 | basil-13b | cedar-70b | draw
j04 | aurora-7b | cedar-70b | model_b
j05 | ember-3b | ember-3b | tie
j06 | basil-13b | fjord-34b | model_c
j01 | aurora-7b | basil-13b | model_b
j07 | cedar-70b | basil-13b | model_a
j08 | basil-13b | aurora-7b | tie
j04 | cedar-70b | aurora-7b | model_a
j09 | aurora-7b | cedar-70b | model_a
j10 | dune-8x7b | aurora-7b | model_b
""",
        "records to skip: a model against itself, unknown votes, and a battle_id logged twice",
    ),
    4: CaseSpec(
        1000.0,
        32.0,
        "\n".join(CLEAN.strip().splitlines()[i] for i in (4, 7, 0, 6, 2, 1, 5, 3)),
        "case 1's battles in another order, which gives other ratings",
    ),
    5: CaseSpec(
        1000.0,
        32.0,
        """
e01 | lynx-7b | orca-7b | tie
e02 | aurora-7b | ember-3b | model_a
e03 | basil-13b | fjord-34b | model_a
e04 | cedar-70b | dune-8x7b | model_b
e05 | aurora-7b | basil-13b | tie
""",
        "models whose ratings are exactly equal, ranked by name",
    ),
    6: CaseSpec(
        1500.0,
        16.0,
        """
g01 | ember-3b | garnet-9b | tie
g02 | ember-3b | fjord-34b | tie (bothbad)
g03 | ember-3b | cedar-70b | model_b
g04 | dune-8x7b | cedar-70b | model_b
g05 | ember-3b | harbor-405b | model_b
g06 | ember-3b | basil-13b | model_b
g07 | fjord-34b | cedar-70b | model_b
g08 | basil-13b | ember-3b | model_a
g09 | basil-13b | fjord-34b | model_b
g10 | fjord-34b | harbor-405b | model_a
g11 | harbor-405b | cedar-70b | model_b
g12 | basil-13b | garnet-9b | model_a
g13 | basil-13b | dune-8x7b | tie (bothbad)
g14 | cedar-70b | basil-13b | model_a
g15 | garnet-9b | cedar-70b | model_b
g16 | ember-3b | cedar-70b | model_b
g17 | harbor-405b | garnet-9b | tie (bothbad)
g18 | harbor-405b | fjord-34b | model_a
g19 | garnet-9b | fjord-34b | tie
g20 | basil-13b | harbor-405b | model_b
g21 | dune-8x7b | harbor-405b | model_b
g22 | garnet-9b | ember-3b | model_a
g23 | cedar-70b | aurora-7b | model_b
g24 | dune-8x7b | harbor-405b | model_b
g25 | fjord-34b | basil-13b | model_a
g26 | garnet-9b | basil-13b | model_b
g27 | aurora-7b | cedar-70b | model_b
g28 | aurora-7b | fjord-34b | model_a
g29 | basil-13b | aurora-7b | model_a
g30 | cedar-70b | fjord-34b | model_a
g07 | fjord-34b | cedar-70b | model_a
g31 | harbor-405b | basil-13b | model_b
g32 | basil-13b | dune-8x7b | model_b
g33 | aurora-7b | basil-13b | model_a
g34 | basil-13b | ember-3b | model_b
g35 | fjord-34b | aurora-7b | tie
g36 | dune-8x7b | basil-13b | tie (bothbad)
g41 | dune-8x7b | dune-8x7b | model_a
g37 | harbor-405b | basil-13b | model_b
g38 | dune-8x7b | cedar-70b | tie
g39 | basil-13b | aurora-7b | model_a
g40 | aurora-7b | basil-13b | model_a
""",
        "a longer log: 8 models, 42 records, K 16 and initial rating 1500",
    ),
}


def parse_log(log: str) -> list[Battle]:
    battles = []
    for line in log.strip().splitlines():
        battle_id, model_a, model_b, winner = (field.strip() for field in line.split("|"))
        battles.append(Battle(battle_id=battle_id, model_a=model_a, model_b=model_b, winner=winner))
    return battles


def battle_record(number: int) -> BattlesOutput:
    """Built-in case ``number``."""
    if number not in SPECS:
        raise ValueError(f"case must be 1 to {CASES}, not {number}")
    spec = SPECS[number]
    return BattlesOutput(
        case=number, initial_rating=spec.initial_rating, k_factor=spec.k_factor, battles=parse_log(spec.log)
    )
