from __future__ import annotations

from pathlib import Path

from contract import KeyOutput, MessageOutput, Method, PuzzleInput
from plugin.cipher import affine_mapping, encode, progressive_shifts, vigenere_shifts

# puzzle id -> (method, encoding mapping or "", encoding shifts or [], original text).
# Each ciphertext is computed from these, never stored.
PUZZLES = {
    "cipher-01": (
        Method.AFFINE,
        affine_mapping(5, 8),
        [],
        (
            "The garden behind the school was full of tall sunflowers, and every morning the children counted how"
            " many bees were visiting them before the first bell rang."
        ),
    ),
    "cipher-02": (
        Method.AFFINE,
        affine_mapping(7, 3),
        [],
        (
            "Our train was delayed by two hours, so we sat in the station cafe, drank hot chocolate and played cards"
            " until the conductor finally called us to board."
        ),
    ),
    "cipher-03": (
        Method.SUBSTITUTION,
        "pdzuxklyafnierbhtcwgoqjvsm",
        [],
        (
            "When the storm finally passed, the fishermen walked down to the harbor to check their boats. Most of"
            " them were fine, but one small blue boat had drifted across the bay and was resting quietly on the"
            " sandy beach near the lighthouse."
        ),
    ),
    "cipher-04": (
        Method.SUBSTITUTION,
        "amhbwrpgfilsokdytnexuvcjzq",
        [],
        (
            "My grandmother keeps a notebook of every recipe she has ever cooked. Some pages are stained with butter"
            " and flour, and a few are written in a language I cannot read yet, but she promised to teach me this"
            " summer."
        ),
    ),
    "cipher-05": (
        Method.VIGENERE,
        "",
        vigenere_shifts("sky"),
        (
            "Scientists placed small cameras along the mountain trail to study the animals that live there. After"
            " one month they had recorded foxes, deer, rabbits and a very curious bear that knocked over two of the"
            " cameras."
        ),
    ),
    "cipher-06": (
        Method.VIGENERE,
        "",
        vigenere_shifts("march"),
        (
            "The city council voted to build a new public library downtown. It will have a rooftop garden, a quiet"
            " reading room for students and a workshop where anyone can learn to repair old bicycles and radios."
        ),
    ),
    "cipher-07": (
        Method.PROGRESSIVE_SHIFT,
        "",
        progressive_shifts(3, 2),
        (
            "The old clock tower rang twelve times, and the whole village stepped outside to watch the fireworks"
            " over the frozen lake."
        ),
    ),
    "cipher-08": (
        Method.PROGRESSIVE_SHIFT,
        "",
        progressive_shifts(10, 5),
        (
            "Please water the tomato plants every evening while I am away, and do not forget to close the gate so"
            " the goats stay inside."
        ),
    ),
}


def _puzzle(puzzle_id: str) -> tuple[Method, str, list[int], str]:
    if puzzle_id not in PUZZLES:
        raise ValueError(f"unknown puzzle {puzzle_id!r}: the puzzles are {', '.join(PUZZLES)}")
    return PUZZLES[puzzle_id]


def get_message(given: PuzzleInput, workspace: Path) -> MessageOutput:
    _method, mapping, shifts, plaintext = _puzzle(given.puzzle_id)
    return MessageOutput(puzzle_id=given.puzzle_id, ciphertext=encode(plaintext, mapping, shifts))


def answer_key(given: PuzzleInput, workspace: Path) -> KeyOutput:
    method, mapping, shifts, plaintext = _puzzle(given.puzzle_id)
    return KeyOutput(
        method=method,
        mapping=mapping,
        shifts=list(shifts),
        ciphertext=encode(plaintext, mapping, shifts),
        plaintext=plaintext,
    )
