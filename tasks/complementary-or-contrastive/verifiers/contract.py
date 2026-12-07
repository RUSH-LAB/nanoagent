"""The one type of the student's contract.py that the solver uses, copied unchanged."""

from enum import Enum


class Environment(Enum):
    BEFORE = "before"
    AFTER = "after"
    WORD_INITIAL = "word-initial"
    WORD_FINAL = "word-final"
    BEFORE_WORD_FINAL = "before-word-final"
    BEFORE_SYLLABLE_FINAL = "before-syllable-final"
    CLOSED_SYLLABLE = "closed-syllable"
