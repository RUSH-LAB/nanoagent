"""Trivial agents and a naive verifier, scored on every batch: the fixture's and the real bundled snapshot's.

An agent that cannot tell duplicates apart must score about 0 here. The naive verifier is what a quick
check would use, plain accuracy against the key; the numbers show what it would reward instead.
"""

from __future__ import annotations

import random
from pathlib import Path
from statistics import mean

import pytest
from conftest import FIXTURE_BATCHES
from test_verifier import answer, given, key, truth

import verifier
from contract import Choice
from plugin import snapshot

CHOICES = [choice.value for choice in Choice]


def scores(tmp_path: Path, agent, batches: int) -> list[float]:
    out = []
    for batch in range(batches):
        reference = key(tmp_path, batch)
        result = verifier.verify_task(
            "triage-batch", given(batch), answer(agent(reference), batch), reference, str(tmp_path)
        )
        out.append(result["score"])
    return out


def plain_accuracy(reference, choices) -> float:
    return mean(choice == right for choice, right in zip(choices, truth(reference)))


def inverted(reference) -> list[str]:
    """Every answer turned around: none where a duplicate is, and a candidate where none is."""
    return ["none" if right != "none" else "c1" for right in truth(reference)]


def check_trivial_agents(tmp_path: Path, batches: int) -> None:
    for choice in CHOICES:
        assert scores(tmp_path, lambda reference, c=choice: [c] * 6, batches) == [0.0] * batches, choice
    assert scores(tmp_path, inverted, batches) == [0.0] * batches
    assert scores(tmp_path, truth, batches) == [1.0] * batches
    rng = random.Random(580)
    guesses = [
        mean(scores(tmp_path, lambda reference: [rng.choice(CHOICES) for _ in range(6)], batches)) for _ in range(20)
    ]
    assert mean(guesses) < 0.05


def test_trivial_agents_score_zero_and_the_oracle_one_on_the_fixture(tmp_path: Path) -> None:
    check_trivial_agents(tmp_path, FIXTURE_BATCHES)


@pytest.mark.bundled
def test_trivial_agents_score_zero_and_the_oracle_one_on_the_real_snapshot(tmp_path: Path) -> None:
    check_trivial_agents(tmp_path, snapshot.BATCHES)


@pytest.mark.bundled
def test_plain_accuracy_would_reward_answering_none_everywhere(tmp_path: Path) -> None:
    batches = range(snapshot.BATCHES)
    none_everywhere = [plain_accuracy(key(tmp_path, b), ["none"] * 6) for b in batches]
    assert set(none_everywhere) == {1 / 3}  # 2 nones in every batch
    best_slot = [max(plain_accuracy(key(tmp_path, b), [c] * 6) for c in CHOICES[:5]) for b in batches]
    assert max(best_slot) == 1 / 3  # no slot is right more than twice
    rng = random.Random(1)
    randomly = mean(plain_accuracy(key(tmp_path, b), [rng.choice(CHOICES) for _ in range(6)]) for b in batches)
    assert 0.12 < randomly < 0.22  # about 1/6
