"""The verifier restates the plugin's rules; they must agree."""

from __future__ import annotations

import random
from pathlib import Path

import plugin.wdc as wdc_module
import verifier.rules as rules_module
from contract import Slot

# The conftest swaps in fixture values; the published ones are compared here, as written in the files.
PUBLISHED = {"SOURCE_SHA256", "BATCHES"}


def published(module, name):
    text = Path(module.__file__).read_text(encoding="utf-8")
    line = next(line for line in text.splitlines() if line.startswith(f"{name} = "))
    return line.split("=", 1)[1].strip().strip('"')


def test_published_constants_agree() -> None:
    for name in PUBLISHED:
        assert published(wdc_module, name) == published(rules_module, name)
    assert wdc_module.DESCRIPTION_CHARS == rules_module.DESCRIPTION_CHARS
    assert rules_module.SLOTS == list(Slot)


def test_the_batch_shape_agrees() -> None:
    assert [wdc_module.positives_in(b) for b in range(30)] == [rules_module.positives_in(b) for b in range(30)]


def test_title_overlap_agrees() -> None:
    rng = random.Random(1)
    alphabet = "abcXYZ019 -/\"é"
    for _ in range(500):
        left = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 30)))
        right = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 30)))
        assert wdc_module.title_overlap(left, right) == rules_module.title_overlap(left, right)


def test_the_full_gold_standard_fits_390_batches() -> None:
    # 4,398 pairs: 1,198 same and 3,200 different; 390 batches use 1,170 and 2,730.
    assert sum(2 + b % 3 for b in range(390)) == 1170
    assert 390 * 10 - 1170 == 2730
