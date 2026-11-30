"""apply_battle: one battle's Elo update."""

from __future__ import annotations

import math
from pathlib import Path

from contract import BattleInput, BattleOutput
from plugin.elo import update


def apply_battle(given: BattleInput, workspace: Path) -> BattleOutput:
    if not (math.isfinite(given.rating_a) and math.isfinite(given.rating_b)):
        raise ValueError("ratings must be finite numbers")
    if not (math.isfinite(given.k_factor) and given.k_factor > 0):
        raise ValueError(f"k_factor must be a positive number, not {given.k_factor}")
    expected_a, new_a, new_b = update(given.rating_a, given.rating_b, given.outcome, given.k_factor)
    return BattleOutput(expected_a=expected_a, new_rating_a=new_a, new_rating_b=new_b)
