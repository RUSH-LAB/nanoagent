"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_MESSAGE = "get_message"
    LETTER_FREQUENCIES = "letter_frequencies"
    SUBSTITUTE = "substitute"
    SHIFT_BY_PATTERN = "shift_by_pattern"
    ANSWER_KEY = "answer_key"


class Task(Enum):
    GET_MESSAGE = "get-message"
    CRACK_MESSAGE = "crack-message"


class Method(Enum):
    CAESAR = "caesar"
    ATBASH = "atbash"
    AFFINE = "affine"
    SUBSTITUTION = "substitution"
    VIGENERE = "vigenere"
    PROGRESSIVE_SHIFT = "progressive_shift"
    TRANSPOSITION = "transposition"
    OTHER = "other"


METHOD = "How the message was encoded"
PLAINTEXT = "The original message, exactly: every letter, space, digit and punctuation mark, in its original case"
MAPPING = (
    "26 lowercase letters: the letter that a becomes, then the letter that b becomes, and so on to z."
    " Letters may repeat"
)
SHIFTS = (
    "Amounts from 0 to 25, 1 to 26 of them: the 1st letter of the text moves forward by the 1st amount, the 2nd"
    " letter by the 2nd, and so on, starting over after the last. Only letters count; other characters are kept"
)


GAVE_UP = (
    "True only if you could not solve it: then submit your best partial attempt, or empty values."
    " False when you believe your answer is right"
)


@dataclass
class PuzzleInput(Output):
    puzzle_id: Annotated[str, "The puzzle's id, e.g. cipher-01"]


@dataclass
class MessageOutput(Output):
    puzzle_id: Annotated[str, "The puzzle's id, as given"]
    ciphertext: Annotated[str, "The encoded message"]


@dataclass
class FrequencyInput(Output):
    text: Annotated[str, "Any text"]
    step: Annotated[int, "Count every step-th letter only; 1 counts every letter. Only letters count"]
    offset: Annotated[int, "Which letter to start from, 0 for the first; less than step"]


@dataclass
class LetterCount(Output):
    letter: Annotated[str, "A lowercase letter a to z"]
    count: Annotated[int, "How often it was counted, upper and lower case together"]


@dataclass
class FrequencyOutput(Output):
    counts: Annotated[list[LetterCount], "Each letter counted, most frequent first, ties in alphabetical order"]
    total_letters: Annotated[int, "How many letters were counted in all"]


@dataclass
class SubstituteInput(Output):
    text: Annotated[str, "The text to change"]
    mapping: Annotated[str, MAPPING]


@dataclass
class PatternInput(Output):
    text: Annotated[str, "The text to change"]
    shifts: Annotated[list[int], SHIFTS]


@dataclass
class TextOutput(Output):
    text: Annotated[str, "The changed text, with case, digits, spaces and punctuation kept"]


@dataclass
class KeyOutput(Output):
    method: Annotated[Method, METHOD]
    mapping: Annotated[str, "For a letter-for-letter method, the 26 letters a to z become when encoding; else empty"]
    shifts: Annotated[list[int], "For a shifting method, the repeating shifts used to encode; else empty"]
    ciphertext: Annotated[str, "The encoded message"]
    plaintext: Annotated[str, PLAINTEXT]


@dataclass
class CrackOutput(Output):
    method: Annotated[Method, METHOD]
    plaintext: Annotated[str, PLAINTEXT]
    gave_up: Annotated[bool, GAVE_UP]


TOOLS = {
    Tool.GET_MESSAGE: (PuzzleInput, MessageOutput),
    Tool.LETTER_FREQUENCIES: (FrequencyInput, FrequencyOutput),
    Tool.SUBSTITUTE: (SubstituteInput, TextOutput),
    Tool.SHIFT_BY_PATTERN: (PatternInput, TextOutput),
    Tool.ANSWER_KEY: (PuzzleInput, KeyOutput),
}
TASKS = {
    Task.GET_MESSAGE: (PuzzleInput, MessageOutput),
    Task.CRACK_MESSAGE: (PuzzleInput, CrackOutput),
}
