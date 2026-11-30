"""The verifier restates the plugin's rules; they must agree."""

from __future__ import annotations

import random
from pathlib import Path

import plugin.snapshot as snapshot_module
import verifier.rules as rules_module
from contract import Choice, Position, Slot

# The conftest swaps in fixture values; the published ones are compared here, as written in the files.
PUBLISHED = {"SNAPSHOT_SHA256", "BATCHES"}


def published(module, name):
    text = Path(module.__file__).read_text(encoding="utf-8")
    line = next(line for line in text.splitlines() if line.startswith(f"{name} = "))
    return line.split("=", 1)[1].strip().strip('"')


def test_published_constants_agree() -> None:
    for name in PUBLISHED:
        assert published(snapshot_module, name) == published(rules_module, name)
    for name in ("NONE_PER_BATCH", "MAX_SAME_SLOT", "EXCERPT_CHARS", "STOPWORDS"):
        assert getattr(snapshot_module, name) == getattr(rules_module, name), name
    assert rules_module.POSITIONS == list(Position) and rules_module.SLOTS == list(Slot)


def test_word_overlap_agrees() -> None:
    rng = random.Random(1)
    alphabet = ["the", "mean", "of", "X", "variance", "é", "1", "-", " ", "?", "Sample", "a", "$\\beta$"]
    for _ in range(500):
        left = " ".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        right = " ".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        assert snapshot_module.word_overlap(left, right) == rules_module.word_overlap(left, right)


def test_hash_order_agrees() -> None:
    ids = list(range(1, 400, 7))
    assert snapshot_module.by_hash(ids) == rules_module.by_hash(ids)


def test_answers_agree() -> None:
    candidates = [11, 22, 33, 44, 55]
    for original in [*candidates, 99]:
        case = snapshot_module.Case(
            snapshot_module.Post(1, "t", "e"), original, tuple(snapshot_module.Post(c, "t", "e") for c in candidates)
        )
        assert Choice(case.answer) == rules_module.answer_for(original, candidates)


def test_the_composition_fixes_the_best_constant_at_one_third() -> None:
    rng = random.Random(2)
    for _ in range(300):
        answers = [rng.choice(list(Choice)) for _ in range(6)]
        if rules_module.composition_holds(answers):
            assert rules_module.best_constant_accuracy(answers) == 2 / 6
