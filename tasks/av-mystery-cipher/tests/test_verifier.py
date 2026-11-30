from __future__ import annotations

from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, PuzzleInput, Task, Tool
from plugin import answer_key, get_message
from plugin.puzzles import PUZZLES

PUZZLE = {"puzzle_id": "cipher-01"}


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict, workspace: Path) -> dict:
    classes = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, classes[0]), build_output(made, classes[1]), str(workspace))


def verify_task(task: str, arguments: dict, output: dict, workspace: Path, reference: dict | None = None) -> dict:
    given, made = TASKS[Task(task)]
    if task == "crack-message":
        output = {"gave_up": False} | output
    pinned = None if reference is None else build_output(reference, TOOLS[Tool.ANSWER_KEY][1])
    return verifier.verify_task(
        task, build_output(arguments, given), build_output(output, made), pinned, str(workspace)
    )


def key(workspace: Path, puzzle_id: str = "cipher-01") -> dict:
    return plain_output(answer_key(PuzzleInput(puzzle_id=puzzle_id), workspace))


def submission(workspace: Path, puzzle_id: str = "cipher-01") -> dict:
    answer = key(workspace, puzzle_id)
    return {"method": answer["method"], "plaintext": answer["plaintext"]}


def crack(workspace: Path, submitted: dict, puzzle_id: str = "cipher-01", reference: dict | None = None) -> dict:
    pinned = key(workspace, puzzle_id) if reference is None else reference
    return verify_task("crack-message", {"puzzle_id": puzzle_id}, submitted, workspace, pinned)


# --- the agent task, against the pinned answer key ---


@pytest.mark.parametrize("puzzle_id", list(PUZZLES))
def test_approves_the_exact_answer_for_every_puzzle(tmp_path: Path, puzzle_id: str) -> None:
    verdict = crack(tmp_path, submission(tmp_path, puzzle_id), puzzle_id)
    assert verdict["valid"] is True and verdict["score"] == 1.0


def test_right_text_wrong_method_is_invalid_with_partial_credit(tmp_path: Path) -> None:
    verdict = crack(tmp_path, submission(tmp_path) | {"method": "caesar"})
    assert verdict["valid"] is False and verdict["score"] == 0.8 and "method" in verdict["message"]


def test_substitution_is_a_right_name_for_an_affine_cipher(tmp_path: Path) -> None:
    # Affine is a letter-for-letter substitution, so naming the general family is not wrong.
    verdict = crack(tmp_path, submission(tmp_path) | {"method": "substitution"})
    assert verdict["valid"] is True and verdict["score"] == 1.0
    # The reverse does not hold: a random substitution is not affine.
    verdict = crack(tmp_path, submission(tmp_path, "cipher-03") | {"method": "affine"}, "cipher-03")
    assert verdict["valid"] is False


def test_one_wrong_character_is_invalid_with_partial_credit(tmp_path: Path) -> None:
    answer = submission(tmp_path)
    text = answer["plaintext"]
    typo = ("X" if text[0] != "X" else "Y") + text[1:]
    verdict = crack(tmp_path, answer | {"plaintext": typo})
    assert verdict["valid"] is False and 0.99 < verdict["score"] < 1.0
    assert verdict["details"]["first_mismatch"] == 0


def test_resubmitted_ciphertext_scores_low(tmp_path: Path) -> None:
    ciphertext = get_message(PuzzleInput(**PUZZLE), tmp_path).ciphertext
    verdict = crack(tmp_path, submission(tmp_path) | {"plaintext": ciphertext})
    assert verdict["valid"] is False and verdict["score"] < 0.4


def test_changed_case_spacing_or_a_missing_tail_is_invalid(tmp_path: Path) -> None:
    answer = submission(tmp_path)
    for plaintext in (answer["plaintext"].upper(), answer["plaintext"] + " ", answer["plaintext"][:-1]):
        assert crack(tmp_path, answer | {"plaintext": plaintext})["valid"] is False


def test_empty_plaintext_scores_only_the_method(tmp_path: Path) -> None:
    verdict = crack(tmp_path, submission(tmp_path) | {"plaintext": ""})
    assert verdict["valid"] is False and verdict["score"] == 0.2 and "empty" in verdict["message"]


def test_refuses_to_judge_without_an_answer_key(tmp_path: Path) -> None:
    verdict = verify_task("crack-message", PUZZLE, submission(tmp_path), tmp_path)
    assert verdict["valid"] is False and "answer key" in verdict["message"]


def test_refuses_to_judge_with_an_inconsistent_answer_key(tmp_path: Path) -> None:
    broken = key(tmp_path) | {"ciphertext": "not the encoding of the plaintext"}
    verdict = crack(tmp_path, submission(tmp_path), reference=broken)
    assert verdict["valid"] is False and "answer key" in verdict["message"]


# --- tool calls and the get-message tool task ---


def test_get_message_tool_task(tmp_path: Path) -> None:
    made = plain_output(get_message(PuzzleInput(**PUZZLE), tmp_path))
    assert verify_task("get-message", PUZZLE, made, tmp_path)["valid"] is True
    assert verify_task("get-message", PUZZLE, made | {"puzzle_id": "cipher-02"}, tmp_path)["valid"] is False
    assert verify_task("get-message", PUZZLE, made | {"ciphertext": ""}, tmp_path)["valid"] is False


@pytest.mark.parametrize(
    ("tool", "value", "valid"),
    [
        ("get_message", PUZZLE, True),
        ("get_message", {"puzzle_id": "../secrets"}, False),
        ("substitute", {"text": "abc", "mapping": "bcdefghijklmnopqrstuvwxyza"}, True),
        ("substitute", {"text": "abc", "mapping": "bcd"}, False),
        ("substitute", {"text": "abc", "mapping": "BCDEFGHIJKLMNOPQRSTUVWXYZA"}, False),
        ("shift_by_pattern", {"text": "abc", "shifts": [0, 25]}, True),
        ("shift_by_pattern", {"text": "abc", "shifts": [26]}, False),
        ("shift_by_pattern", {"text": "abc", "shifts": []}, False),
        ("shift_by_pattern", {"text": "abc", "shifts": [1] * 27}, False),
        ("letter_frequencies", {"text": "", "step": 1, "offset": 0}, True),
        ("letter_frequencies", {"text": "abc", "step": 0, "offset": 0}, False),
        ("letter_frequencies", {"text": "abc", "step": 3, "offset": 3}, False),
    ],
)
def test_checks_tool_inputs(tool: str, value: dict, valid: bool) -> None:
    assert verify_input(tool, value)["valid"] is valid


def test_recomputes_tool_outputs(tmp_path: Path) -> None:
    shifted = {"text": "Hello", "mapping": "defghijklmnopqrstuvwxyzabc"}
    assert verify_output("substitute", shifted, {"text": "Khoor"}, tmp_path)["valid"] is True
    assert verify_output("substitute", shifted, {"text": "Hello"}, tmp_path)["valid"] is False
    pattern = {"text": "aa, aa", "shifts": [1, 2]}
    assert verify_output("shift_by_pattern", pattern, {"text": "bc, bc"}, tmp_path)["valid"] is True
    assert verify_output("shift_by_pattern", pattern, {"text": "bc, cb"}, tmp_path)["valid"] is False
    every = {"text": "abcabc", "step": 2, "offset": 1}
    counts = {"counts": [{"letter": "a", "count": 1}, {"letter": "b", "count": 1}, {"letter": "c", "count": 1}]}
    assert verify_output("letter_frequencies", every, counts | {"total_letters": 3}, tmp_path)["valid"] is True
    assert verify_output("letter_frequencies", every, counts | {"total_letters": 6}, tmp_path)["valid"] is False


def test_checks_the_answer_key_is_consistent(tmp_path: Path) -> None:
    good = key(tmp_path)
    assert verify_output("answer_key", PUZZLE, good, tmp_path)["valid"] is True
    assert verify_output("answer_key", PUZZLE, good | {"plaintext": "changed"}, tmp_path)["valid"] is False


def test_giving_up_is_a_failure_with_the_attempt_kept_in_details(tmp_path: Path) -> None:
    verdict = crack(tmp_path, submission(tmp_path) | {"gave_up": True})
    assert verdict["valid"] is False and verdict["score"] == 0.0 and "gave up" in verdict["message"]
    assert verdict["details"]["attempt_score"] == 1.0
    assert verdict["details"]["gave_up"] is True
    verdict = crack(tmp_path, {"method": "other", "plaintext": "", "gave_up": True})
    assert verdict["valid"] is False and verdict["score"] == 0.0 and "gave up" in verdict["message"]
