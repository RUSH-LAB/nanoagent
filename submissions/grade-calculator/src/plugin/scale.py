"""letter_on_standard_scale: the common 90/80/70/60 scale, which a syllabus may override."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from contract import Letter, StandardScaleInput, StandardScaleOutput
from plugin.rules import RuleError, number

STANDARD = ((Letter.A, Fraction(90)), (Letter.B, Fraction(80)), (Letter.C, Fraction(70)), (Letter.D, Fraction(60)))


def letter_on_standard_scale(given: StandardScaleInput, workspace: Path) -> StandardScaleOutput:
    percent = number(given.percent, "percent")
    if not 0 <= percent <= 100:
        raise RuleError(f"a percentage runs from 0 to 100, not {given.percent}")
    letter = next((letter for letter, minimum in STANDARD if percent >= minimum), Letter.F)
    return StandardScaleOutput(percent=given.percent, letter=letter)
