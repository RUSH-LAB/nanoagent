"""Trivial agents and a naive verifier, scored on every batch of the fixture.

An agent that cannot tell pairs apart must score about 0 here. The naive verifier is what a quick
check would use, plain accuracy against the key; the numbers show what it would reward instead.
"""

from __future__ import annotations

import random
from pathlib import Path
from statistics import mean

from conftest import FIXTURE_BATCHES
from test_verifier import answer, given, key, truth

import verifier
from contract import Slot


def scores(tmp_path: Path, agent) -> list[float]:
    out = []
    for batch in range(FIXTURE_BATCHES):
        reference = key(tmp_path, batch)
        result = verifier.verify_task("match-pairs", given(batch), answer(agent(reference), batch), reference, str(tmp_path))
        out.append(result["score"])
    return out


def naive_accuracy(reference, slots) -> float:
    marked = set(slots)
    return mean((entry.slot in marked) == entry.same for entry in reference.keys)


def test_trivial_agents_score_zero_and_the_oracle_one(tmp_path: Path) -> None:
    assert scores(tmp_path, lambda reference: []) == [0.0] * FIXTURE_BATCHES
    assert scores(tmp_path, lambda reference: list(Slot)) == [0.0] * FIXTURE_BATCHES
    assert scores(tmp_path, truth) == [1.0] * FIXTURE_BATCHES


def test_random_guessing_scores_near_zero(tmp_path: Path) -> None:
    rng = random.Random(580)
    guesses = [mean(scores(tmp_path, lambda reference: [s for s in Slot if rng.random() < 0.5])) for _ in range(40)]
    assert mean(guesses) < 0.2


def test_plain_accuracy_would_reward_calling_everything_different(tmp_path: Path) -> None:
    accuracies = [naive_accuracy(key(tmp_path, batch), []) for batch in range(FIXTURE_BATCHES)]
    assert min(accuracies) == 0.6 and max(accuracies) == 0.8  # 2 to 4 matches out of 10
