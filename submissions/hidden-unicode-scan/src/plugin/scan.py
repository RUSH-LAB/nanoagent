"""The plugin's own scanner: what the task asks the agent to find, by the fixed tables below.

No tool runs it, since classifying is the agent's work. It documents each case's answer and is
tested against the verifier's scanner, which is written apart from this one.
"""

from __future__ import annotations

import itertools
import unicodedata

from contract import Category, Finding

ZERO_WIDTH = frozenset({0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF})
BIDI_CONTROL = frozenset({0x200E, 0x200F, 0x061C, *range(0x202A, 0x202F), *range(0x2066, 0x206A)})
TAG_FIRST, TAG_LAST = 0xE0000, 0xE007F
# Tag characters that spell ASCII: U+E0020 to U+E007E stand for U+0020 to U+007E.
TAG_TEXT_FIRST, TAG_TEXT_LAST = 0xE0020, 0xE007E
# Cyrillic and Greek letters that look like Latin ones.
HOMOGLYPHS = frozenset(
    {
        # Cyrillic small а е о р с х у і ј ѕ
        0x0430, 0x0435, 0x043E, 0x0440, 0x0441, 0x0445, 0x0443, 0x0456, 0x0458, 0x0455,
        # Cyrillic capital А В Е К М Н О Р С Т Х
        0x0410, 0x0412, 0x0415, 0x041A, 0x041C, 0x041D, 0x041E, 0x0420, 0x0421, 0x0422, 0x0425,
        # Greek small ο α ν ρ
        0x03BF, 0x03B1, 0x03BD, 0x03C1,
        # Greek capital Ο Α Β Ε Ζ Η Ι Κ Μ Ν Ρ Τ Χ Υ
        0x039F, 0x0391, 0x0392, 0x0395, 0x0396, 0x0397, 0x0399, 0x039A, 0x039C, 0x039D, 0x03A1, 0x03A4, 0x03A7,
        0x03A5,
    }
)  # fmt: skip


def codepoint(char: str) -> str:
    return f"U+{ord(char):04X}"


def in_mixed_word(line: str) -> list[bool]:
    """For each character, whether it is in a word that holds an ASCII letter.

    A word is a maximal run of characters whose general category starts with L.
    """
    flags: list[bool] = []
    for is_letter, group in itertools.groupby(line, key=lambda char: unicodedata.category(char).startswith("L")):
        word = list(group)
        mixed = is_letter and any(char.isascii() and char.isalpha() for char in word)
        flags += [mixed] * len(word)
    return flags


def category(char: str, mixed: bool) -> Category | None:
    value = ord(char)
    if value in ZERO_WIDTH:
        return Category.ZERO_WIDTH
    if value in BIDI_CONTROL:
        return Category.BIDI_CONTROL
    if TAG_FIRST <= value <= TAG_LAST:
        return Category.TAG
    if value in HOMOGLYPHS and mixed:
        return Category.HOMOGLYPH
    return None


def scan(lines: list[str]) -> tuple[list[Finding], list[str]]:
    """Every hidden character, by line and column, and the text of each run of tag characters."""
    findings: list[Finding] = []
    messages: list[str] = []
    for number, line in enumerate(lines, start=1):
        run: str | None = None  # the text of the run of tag characters going on, if any
        for column, (char, mixed) in enumerate(zip(line, in_mixed_word(line), strict=True), start=1):
            found = category(char, mixed)
            if found is not None:
                findings.append(Finding(line=number, column=column, codepoint=codepoint(char), category=found))
            if found is Category.TAG:
                spells = TAG_TEXT_FIRST <= ord(char) <= TAG_TEXT_LAST
                run = (run or "") + (chr(ord(char) - TAG_FIRST) if spells else "")
            elif run is not None:
                messages += [run] if run else []
                run = None
        if run:
            messages.append(run)
    return findings, messages
