"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from typing import Annotated


MAPPING = (
    "26 lowercase letters: the letter that a becomes, then the letter that b becomes, and so on to z."
    " Letters may repeat"
)


SHIFTS = (
    "Amounts from 0 to 25, 1 to 26 of them: the 1st letter of the text moves forward by the 1st amount, the 2nd"
    " letter by the 2nd, and so on, starting over after the last. Only letters count; other characters are kept"
)


@dataclass
class FrequencyInput:
    text: Annotated[str, "Any text"]
    step: Annotated[int, "Count every step-th letter only; 1 counts every letter. Only letters count"]
    offset: Annotated[int, "Which letter to start from, 0 for the first; less than step"]


@dataclass
class LetterCount:
    letter: Annotated[str, "A lowercase letter a to z"]
    count: Annotated[int, "How often it was counted, upper and lower case together"]


@dataclass
class FrequencyOutput:
    counts: Annotated[list[LetterCount], "Each letter counted, most frequent first, ties in alphabetical order"]
    total_letters: Annotated[int, "How many letters were counted in all"]


@dataclass
class SubstituteInput:
    text: Annotated[str, "The text to change"]
    mapping: Annotated[str, MAPPING]


@dataclass
class PatternInput:
    text: Annotated[str, "The text to change"]
    shifts: Annotated[list[int], SHIFTS]


@dataclass
class TextOutput:
    text: Annotated[str, "The changed text, with case, digits, spaces and punctuation kept"]
