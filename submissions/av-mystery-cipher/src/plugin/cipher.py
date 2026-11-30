from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

from contract import FrequencyInput, FrequencyOutput, LetterCount, PatternInput, SubstituteInput, TextOutput

LOWER = "abcdefghijklmnopqrstuvwxyz"
UPPER = LOWER.upper()


def substitute_text(text: str, mapping: str) -> str:
    """Each letter replaced by ``mapping``'s letter at its alphabet position, keeping its case."""
    return text.translate(str.maketrans(LOWER + UPPER, mapping + mapping.upper()))


def pattern_shift(text: str, shifts: list[int]) -> str:
    """The n-th letter moved forward by ``shifts[n % len(shifts)]``; other characters kept and not counted."""
    out, n = [], 0
    for char in text:
        alphabet = LOWER if char in LOWER else UPPER if char in UPPER else None
        if alphabet is None:
            out.append(char)
            continue
        out.append(alphabet[(alphabet.index(char) + shifts[n % len(shifts)]) % 26])
        n += 1
    return "".join(out)


def encode(plaintext: str, mapping: str, shifts: list[int]) -> str:
    """A puzzle's encoding: a letter mapping when it has one, else its repeating shifts."""
    return substitute_text(plaintext, mapping) if mapping else pattern_shift(plaintext, shifts)


def affine_mapping(a: int, b: int) -> str:
    if math.gcd(a, 26) != 1:
        raise ValueError(f"a={a} must be coprime with 26")
    return "".join(LOWER[(a * x + b) % 26] for x in range(26))


def vigenere_shifts(key: str) -> list[int]:
    return [LOWER.index(char) for char in key]


def progressive_shifts(start: int, step: int) -> list[int]:
    """The shift begins at ``start`` and grows by ``step`` each letter; it repeats within 26 letters."""
    return [(start + step * n) % 26 for n in range(26)]


def substitute(given: SubstituteInput, workspace: Path) -> TextOutput:
    if len(given.mapping) != 26 or any(char not in LOWER for char in given.mapping):
        raise ValueError("mapping must be exactly 26 lowercase letters")
    return TextOutput(text=substitute_text(given.text, given.mapping))


def shift_by_pattern(given: PatternInput, workspace: Path) -> TextOutput:
    if not 1 <= len(given.shifts) <= 26:
        raise ValueError("shifts must hold 1 to 26 amounts")
    if any(not 0 <= shift <= 25 for shift in given.shifts):
        raise ValueError("each shift must be 0 to 25")
    return TextOutput(text=pattern_shift(given.text, given.shifts))


def letter_frequencies(given: FrequencyInput, workspace: Path) -> FrequencyOutput:
    if given.step < 1 or not 0 <= given.offset < given.step:
        raise ValueError("step must be at least 1 and offset from 0 to step - 1")
    letters = [char for char in given.text.lower() if char in LOWER][given.offset :: given.step]
    ranked = sorted(Counter(letters).items(), key=lambda item: (-item[1], item[0]))
    return FrequencyOutput(
        counts=[LetterCount(letter=letter, count=count) for letter, count in ranked],
        total_letters=len(letters),
    )
