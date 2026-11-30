"""The verifier on contract instances built the way NanoAgent's sandbox builds them: from plain JSON."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from conftest import FIXTURE_BATCHES
from slimconfig import build_output, plain_output

import verifier
from contract import BatchInput, BatchOutput, Choice, PinOutput, Position, TriageOutput
from plugin.triage import pin_answers, read_batch

BATCH = 1
FIELDS = [position.value for position in Position]


def sandboxed(value, cls):
    return build_output(plain_output(value), cls)


def given(batch: int = BATCH) -> BatchInput:
    return build_output({"batch": batch}, BatchInput)


def key(tmp_path: Path, batch: int = BATCH) -> PinOutput:
    return sandboxed(pin_answers(given(batch), tmp_path), PinOutput)


def truth(reference: PinOutput) -> list[str]:
    return [entry.answer.value for entry in reference.keys]


def nested(batch: int, choices: list[str]) -> dict:
    """A triage output as JSON: the batch and the six choices in their three pairs."""
    q = dict(zip(FIELDS, choices, strict=True))
    return {
        "batch": batch,
        "q1_q2": {"q1": q["q1"], "q2": q["q2"]},
        "q3_q4": {"q3": q["q3"], "q4": q["q4"]},
        "q5_q6": {"q5": q["q5"], "q6": q["q6"]},
    }


def answer(choices: list[str], batch: int = BATCH) -> TriageOutput:
    return build_output(nested(batch, choices), TriageOutput)


def verdict(output, reference, tmp_path: Path, batch: int = BATCH):
    return verifier.verify_task("triage-batch", given(batch), output, reference, str(tmp_path))


def other(choice: str) -> str:
    """A wrong choice for a question whose right one is ``choice``."""
    return "none" if choice != "none" else "c1"


def test_oracle_answer_scores_one(tmp_path: Path) -> None:
    for batch in range(FIXTURE_BATCHES):
        reference = key(tmp_path, batch)
        result = verdict(answer(truth(reference), batch), reference, tmp_path, batch)
        assert result["valid"] is True and result["score"] == 1.0
        assert result["message"] == (
            "6 of 6 questions right: 4 of 4 duplicates found, 2 of 2 questions without a duplicate answered none"
        )


@pytest.mark.parametrize("wrong, score", [(1, 0.75), (2, 0.5), (3, 0.25), (4, 0.0), (6, 0.0)])
def test_each_wrong_answer_costs_a_quarter(tmp_path: Path, wrong: int, score: float) -> None:
    reference = key(tmp_path)
    choices = truth(reference)
    choices = [other(c) for c in choices[:wrong]] + choices[wrong:]
    result = verdict(answer(choices), reference, tmp_path)
    assert result["valid"] is False and result["score"] == score
    assert result["details"]["right"] == 6 - wrong


def test_a_missed_none_and_a_wrong_slot_are_both_wrong(tmp_path: Path) -> None:
    reference = key(tmp_path)
    choices = truth(reference)
    none_at = choices.index("none")
    dup_at = next(i for i, c in enumerate(choices) if c != "none")
    choices[none_at] = "c5"
    choices[dup_at] = "c5" if choices[dup_at] != "c5" else "c4"
    result = verdict(answer(choices), reference, tmp_path)
    failing = [row["id"] for row in result["details"]["constraints"] if not row["ok"]]
    assert failing == sorted([f"q{none_at + 1}-right", f"q{dup_at + 1}-right"])
    assert result["score"] == 0.5


@pytest.mark.parametrize("choice", [c.value for c in Choice])
def test_answering_every_question_alike_scores_zero(tmp_path: Path, choice: str) -> None:
    for batch in range(FIXTURE_BATCHES):
        reference = key(tmp_path, batch)
        result = verdict(answer([choice] * 6, batch), reference, tmp_path, batch)
        assert result["valid"] is False and result["score"] == 0.0


def test_an_answer_to_another_batch_scores_zero(tmp_path: Path) -> None:
    reference = key(tmp_path)
    result = verdict(answer(truth(reference), batch=BATCH + 1), reference, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert result["message"].startswith("The output answers the task's batch")


def test_a_missing_answer_key_scores_zero(tmp_path: Path) -> None:
    result = verdict(answer(["none"] * 6), None, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert "answer key" in result["message"]


def tampered(reference: PinOutput, **changes) -> PinOutput:
    return sandboxed(replace(reference, **changes), PinOutput)


def with_key(reference: PinOutput, index: int, **changes) -> list:
    keys = list(reference.keys)
    keys[index] = replace(keys[index], **changes)
    return keys


def first_dup(reference: PinOutput) -> int:
    return next(i for i, entry in enumerate(reference.keys) if entry.answer is not Choice.NONE)


@pytest.mark.parametrize(
    "change, failing",
    [
        (lambda r: {"snapshot_sha256": "0" * 64}, "key-source"),
        (lambda r: {"batch": BATCH + 1}, "key-batch"),
        (lambda r: {"keys": list(reversed(r.keys))}, "key-questions"),
        (lambda r: {"keys": r.keys[:5]}, "key-questions"),
        (lambda r: {"keys": with_key(r, 1, question_id=r.keys[0].question_id)}, "key-questions"),
        (lambda r: {"keys": with_key(r, 0, candidate_ids=r.keys[0].candidate_ids[:4])}, "key-candidates"),
        (lambda r: {"keys": with_key(r, 0, candidate_ids=list(reversed(r.keys[0].candidate_ids)))}, "key-candidates"),
        (
            lambda r: {"keys": with_key(r, 0, candidate_ids=[r.keys[0].question_id] + r.keys[0].candidate_ids[1:])},
            "key-candidates",
        ),
        (lambda r: {"keys": with_key(r, first_dup(r), answer=Choice.NONE)}, "key-answers"),
        (lambda r: {"keys": with_key(r, first_dup(r), original_id=1)}, "key-answers"),
        (
            lambda r: {"keys": [replace(k, answer=Choice.NONE, original_id=1) for k in r.keys]},
            "key-composition",
        ),
    ],
    ids=[
        "other-file",
        "other-batch",
        "reordered",
        "question-missing",
        "duplicate-question",
        "four-candidates",
        "candidates-reordered",
        "question-among-candidates",
        "answer-not-original",
        "original-moved",
        "all-none",
    ],
)
def test_a_tampered_answer_key_is_refused(tmp_path: Path, change, failing: str) -> None:
    reference = key(tmp_path)
    broken = tampered(reference, **change(reference))
    result = verdict(answer(truth(reference)), broken, tmp_path)
    assert result["valid"] is False and result["score"] == 0.0
    assert failing in [item["id"] for item in result["details"]["constraints"] if not item["ok"]]
    assert verifier.verify_output("pin_answers", given(), broken, str(tmp_path))["valid"] is False


def test_the_pinned_key_passes_its_own_check(tmp_path: Path) -> None:
    for batch in range(FIXTURE_BATCHES):
        assert verifier.verify_output("pin_answers", given(batch), key(tmp_path, batch), str(tmp_path))["valid"] is True


@pytest.mark.parametrize("tool", ["read_batch", "pin_answers"])
def test_inputs_must_name_an_existing_batch(tool: str) -> None:
    assert verifier.verify_input(tool, given(0))["valid"] is True
    assert verifier.verify_input(tool, given(FIXTURE_BATCHES - 1))["valid"] is True
    assert verifier.verify_input(tool, given(-1))["valid"] is False
    assert verifier.verify_input(tool, given(FIXTURE_BATCHES))["valid"] is False


def test_read_batch_output_is_checked(tmp_path: Path) -> None:
    shown = sandboxed(read_batch(given(), tmp_path), BatchOutput)
    assert verifier.verify_output("read_batch", given(), shown, str(tmp_path))["valid"] is True
    questions = shown.questions
    first = questions[0]
    candidate = first.candidates[0]

    def first_candidate(**changes):
        return [replace(first, candidates=[replace(candidate, **changes)] + first.candidates[1:])] + questions[1:]

    cases = {
        "other batch": replace(shown, batch=BATCH + 1),
        "a question missing": replace(shown, questions=questions[:-1]),
        "questions reordered": replace(shown, questions=[questions[1], questions[0]] + questions[2:]),
        "a candidate missing": replace(
            shown, questions=[replace(first, candidates=first.candidates[:4])] + questions[1:]
        ),
        "candidates reordered": replace(
            shown, questions=[replace(first, candidates=list(reversed(first.candidates)))] + questions[1:]
        ),
        "fabricated hint": replace(shown, questions=first_candidate(word_overlap_hint=0.99)),
        "empty title": replace(shown, questions=[replace(first, title=" ")] + questions[1:]),
        "long excerpt": replace(shown, questions=first_candidate(excerpt="x" * 401)),
        "leaked question link": replace(shown, questions=first_candidate(excerpt="see /questions/12345 for this")),
    }
    for name, bad in cases.items():
        result = verifier.verify_output("read_batch", given(), sandboxed(bad, BatchOutput), str(tmp_path))
        assert result["valid"] is False, name


def test_the_verdict_is_deterministic_and_small(tmp_path: Path) -> None:
    reference = key(tmp_path)
    output = answer(truth(reference)[:3] + ["none", "c5", "c1"])
    first = json.dumps(verdict(output, reference, tmp_path), sort_keys=True)
    second = json.dumps(verdict(output, reference, tmp_path), sort_keys=True)
    assert first == second
    assert len(first) < 8000, "the verdict lands in the chat's context: keep it small"
