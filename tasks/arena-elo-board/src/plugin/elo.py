"""One Elo update, as apply_battle computes it."""

from __future__ import annotations

from contract import Outcome

SCORES = {Outcome.A_WINS: 1.0, Outcome.B_WINS: 0.0, Outcome.TIE: 0.5}


def update(rating_a: float, rating_b: float, outcome: Outcome, k_factor: float) -> tuple[float, float, float]:
    """Model A's expected score and both ratings after the battle."""
    score_a = SCORES[outcome]
    expected_a = 1 / (1 + 10 ** ((rating_b - rating_a) / 400))
    new_a = rating_a + k_factor * (score_a - expected_a)
    new_b = rating_b + k_factor * ((1 - score_a) - (1 - expected_a))
    return expected_a, new_a, new_b
