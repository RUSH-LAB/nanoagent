"""The verifier on contract instances built the way NanoAgent's sandbox builds them: from plain JSON."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import FIXTURE_BATCHES
from slimconfig import build_output, plain_output

import verifier
from contract import BatchInput, MatchOutput, PairsOutput, PinOutput, Slot
from plugin.pairs import pin_pairs, read_pairs

BATCH = 5  # 2 + 5 % 3 = 4 matches


def sandboxed(value, cls):
    return build_output(plain_output(value), cls)


def given(batch: int = BATCH) -> BatchInput:
    return build_output({"batch": batch}, BatchInput)


def key(tmp_path: Path, batch: int = BATCH) -> PinOutput:
    return sandboxed(pin_pairs(given(batch), tmp_path), PinOutput)


def grouped(batch: int, same: list[str]) -> dict:
    """A match output as JSON: the batch and the same-product slots in their three groups."""
    return {
        "batch": batch,
        "p01_p04": {"same": [slot for slot in same if slot <= "p04"]},
        "p05_p07": {"same": [slot for slot in same if "p05" <= slot <= "p07"]},
        "p08_p10": {"same": [slot for slot in same if slot >= "p08"]},
    }


def answer(slots, batch: int = BATCH) -> MatchOutput:
    return build_output(grouped(batch, [slot.value for slot in slots]), MatchOutput)


def truth(reference: PinOutput) -> list[Slot]:
    return [entry.slot for entry in reference.keys if entry.same]


def verdict(output, reference, tmp_path: Path, batch: int = BATCH):
    return verifier.verify_task("match-pairs", given(batch), output, reference, str(tmp_path))


def test_oracle_answer_scores_one(tmp_path: Path) -> None:
    for batch in range(FIXTURE_BATCHES):
        reference = key(tmp_path, batch)
        result = verdict(answer(truth(reference), batch), reference, tmp_path, batch)
        assert result["valid"] is True and result["score"] == 1.0
        assert result["message"] == f"10 of 10 pairs right: found {2 + batch % 3} of {2 + batch % 3} matches, 0 false matches"


def test_a_missed_match_is_invalid_with_partial_credit(tmp_path: Path) -> None:
    reference = key(tmp_path)
    result = verdict(answer(truth(reference)[1:]), reference, tmp_path)
    assert result["valid"] is False
    assert result["score"] == 0.75  # 3/4 found + 6/6 left out - 1
    assert result["details"]["false_negatives"] == 1


def test_a_false_match_is_invalid_with_partial_credit(tmp_path: Path) -> None:
    reference = key(tmp_path)
    wrong = next(slot for slot in Slot if slot not in truth(reference))
    result = verdict(answer(truth(reference) + [wrong]), reference, tmp_path)
    assert result["valid"] is False
    assert result["score"] == round(1 + 5 / 6 - 1, 4)
    assert "1 false match" in result["message"]


@pytest.mark.parametrize("slots", [[], list(Slot)], ids=["none-same", "all-same"])
def test_answering_every_pair_alike_scores_zero(tmp_path: Path, slots) -> None:
    reference = key(tmp_path)
    result = verdict(answer(slots), reference, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0


def test_inverting_every_answer_scores_zero_not_negative(tmp_path: Path) -> None:
    reference = key(tmp_path)
    result = verdict(answer([slot for slot in Slot if slot not in truth(reference)]), reference, tmp_path)
    assert result["score"] == 0.0


def test_an_answer_to_another_batch_scores_zero(tmp_path: Path) -> None:
    reference = key(tmp_path)
    result = verdict(answer(truth(reference), batch=BATCH + 1), reference, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert result["message"].startswith("The output answers the task's batch")


def test_a_missing_answer_key_scores_zero(tmp_path: Path) -> None:
    result = verdict(answer([]), None, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert "answer key" in result["message"]


def tampered(reference: PinOutput, **changes) -> PinOutput:
    return sandboxed(replace(reference, **changes), PinOutput)


@pytest.mark.parametrize(
    "change, failing",
    [
        (lambda r: {"source_sha256": "0" * 64}, "key-source"),
        (lambda r: {"batch": BATCH + 1}, "key-batch"),
        (lambda r: {"keys": list(reversed(r.keys))}, "key-slots"),
        (lambda r: {"keys": [replace(r.keys[0], pair_id=r.keys[1].pair_id)] + r.keys[1:]}, "key-pairs"),
        (lambda r: {"keys": [replace(r.keys[0], pair_id="not-an-id")] + r.keys[1:]}, "key-pairs"),
        (lambda r: {"keys": [replace(k, same=False) for k in r.keys]}, "key-matches"),
    ],
    ids=["other-file", "other-batch", "reordered", "duplicate-pair", "malformed-id", "labels-flipped"],
)
def test_a_tampered_answer_key_is_refused(tmp_path: Path, change, failing: str) -> None:
    reference = key(tmp_path)
    broken = tampered(reference, **change(reference))
    result = verdict(answer(truth(reference)), broken, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert failing in [item["id"] for item in result["details"]["constraints"] if not item["ok"]]
    assert verifier.verify_output("pin_pairs", given(), broken, str(tmp_path))["valid"] is False


@pytest.mark.parametrize("tool", ["read_pairs", "pin_pairs"])
def test_inputs_must_name_an_existing_batch(tool: str) -> None:
    assert verifier.verify_input(tool, given(0))["valid"] is True
    assert verifier.verify_input(tool, given(FIXTURE_BATCHES - 1))["valid"] is True
    assert verifier.verify_input(tool, given(-1))["valid"] is False
    assert verifier.verify_input(tool, given(FIXTURE_BATCHES))["valid"] is False


def test_read_pairs_output_is_checked(tmp_path: Path) -> None:
    shown = sandboxed(read_pairs(given(), tmp_path), PairsOutput)
    assert verifier.verify_output("read_pairs", given(), shown, str(tmp_path))["valid"] is True
    pairs = shown.pairs
    cases = {
        "other batch": replace(shown, batch=BATCH + 1),
        "a pair missing": replace(shown, pairs=pairs[:-1]),
        "slots reordered": replace(shown, pairs=[pairs[1], pairs[0]] + pairs[2:]),
        "fabricated hint": replace(shown, pairs=[replace(pairs[0], title_overlap=0.99)] + pairs[1:]),
        "empty title": replace(shown, pairs=[replace(pairs[0], left=replace(pairs[0].left, title=" "))] + pairs[1:]),
        "long description": replace(
            shown, pairs=[replace(pairs[0], left=replace(pairs[0].left, description="x" * 301))] + pairs[1:]
        ),
    }
    for name, bad in cases.items():
        result = verifier.verify_output("read_pairs", given(), sandboxed(bad, PairsOutput), str(tmp_path))
        assert result["valid"] is False, name


def test_the_verdict_is_deterministic_and_small(tmp_path: Path) -> None:
    reference = key(tmp_path)
    output = answer(truth(reference)[:2])
    first = json.dumps(verdict(output, reference, tmp_path), sort_keys=True)
    second = json.dumps(verdict(output, reference, tmp_path), sort_keys=True)
    assert first == second
    assert len(first) < 8000, "the verdict lands in the chat's context: keep it small"
