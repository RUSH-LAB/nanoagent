from __future__ import annotations

from pathlib import Path

import pytest

from contract import FrequencyInput, KeyOutput, Method, PatternInput, PuzzleInput, SubstituteInput, Tool
from plugin import answer_key, get_message, letter_frequencies, shift_by_pattern, substitute
from plugin.budget import BUDGET, Budget, BudgetSpent
from plugin.cipher import affine_mapping, encode, progressive_shifts, vigenere_shifts
from plugin.puzzles import PUZZLES

ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def test_substitute_maps_each_letter_and_keeps_case_and_symbols(tmp_path: Path) -> None:
    caesar3 = ALPHABET[3:] + ALPHABET[:3]
    assert substitute(SubstituteInput(text="Hello, Zoo 42!", mapping=caesar3), tmp_path).text == "Khoor, Crr 42!"
    with pytest.raises(ValueError, match="26 lowercase letters"):
        substitute(SubstituteInput(text="abc", mapping="abc"), tmp_path)


def test_shift_by_pattern_cycles_over_letters_only(tmp_path: Path) -> None:
    assert shift_by_pattern(PatternInput(text="aa, aa", shifts=[1, 2]), tmp_path).text == "bc, bc"
    assert shift_by_pattern(PatternInput(text="Zz", shifts=[1]), tmp_path).text == "Aa"
    with pytest.raises(ValueError, match="0 to 25"):
        shift_by_pattern(PatternInput(text="abc", shifts=[26]), tmp_path)
    with pytest.raises(ValueError, match="1 to 26"):
        shift_by_pattern(PatternInput(text="abc", shifts=[]), tmp_path)


def test_letter_frequencies_can_count_every_nth_letter(tmp_path: Path) -> None:
    def counts(text: str, step: int, offset: int) -> list[tuple[str, int]]:
        output = letter_frequencies(FrequencyInput(text=text, step=step, offset=offset), tmp_path)
        return [(count.letter, count.count) for count in output.counts]

    assert counts("Bab, a! 9", 1, 0) == [("a", 2), ("b", 2)]
    # letters only, then every 2nd from the 2nd: "abcabc" -> b, a, c
    assert counts("ab-c abc", 2, 1) == [("a", 1), ("b", 1), ("c", 1)]
    with pytest.raises(ValueError, match="offset"):
        counts("abc", 2, 2)


def test_key_helpers() -> None:
    assert affine_mapping(1, 3) == ALPHABET[3:] + ALPHABET[:3]
    assert len(set(affine_mapping(5, 8))) == 26
    with pytest.raises(ValueError, match="coprime"):
        affine_mapping(2, 1)
    assert vigenere_shifts("sky") == [18, 10, 24]
    assert progressive_shifts(3, 2)[:3] == [3, 5, 7] and len(progressive_shifts(3, 2)) == 26


def test_every_puzzle_decodes_to_its_answer_key(tmp_path: Path) -> None:
    methods = []
    for puzzle_id in PUZZLES:
        message = get_message(PuzzleInput(puzzle_id=puzzle_id), tmp_path)
        key = answer_key(PuzzleInput(puzzle_id=puzzle_id), tmp_path)
        assert isinstance(key, KeyOutput) and message.ciphertext == key.ciphertext
        assert encode(key.plaintext, key.mapping, key.shifts) == message.ciphertext != key.plaintext
        methods.append(key.method)
    assert sorted(m.value for m in methods) == sorted(
        ["affine", "affine", "substitution", "substitution", "vigenere", "vigenere", "progressive_shift"] * 1
        + ["progressive_shift"]
    )
    assert Method.CAESAR not in methods


def test_unknown_puzzle_raises(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="unknown puzzle"):
        get_message(PuzzleInput(puzzle_id="cipher-99"), tmp_path)


def test_budget_allows_twelve_calls_per_puzzle_then_refuses() -> None:
    budget = Budget(limit=12)
    budget.charge(Tool.GET_MESSAGE, {"puzzle_id": "cipher-01"})
    for _ in range(11):
        budget.charge(Tool.SUBSTITUTE, {})
    with pytest.raises(BudgetSpent, match="submit your best answer now, or set gave_up"):
        budget.charge(Tool.LETTER_FREQUENCIES, {})
    with pytest.raises(BudgetSpent):
        budget.charge(Tool.GET_MESSAGE, {"puzzle_id": "cipher-01"})
    # A new puzzle starts a new budget; the answer key never counts.
    budget.charge(Tool.GET_MESSAGE, {"puzzle_id": "cipher-02"})
    for _ in range(20):
        budget.charge(Tool.ANSWER_KEY, {"puzzle_id": "cipher-02"})
    assert budget.used == 1 and BUDGET.limit == 12
