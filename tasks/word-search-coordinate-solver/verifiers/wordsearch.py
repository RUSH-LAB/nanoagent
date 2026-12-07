"""The five cases' shared solver and check (copied into tasks/word-search-coordinate-solver/verifiers/wordsearch.py):
reads a word search printout (a title, the grid as spaced capital letters, then WORD BANK and its words), finds every
word with the student's rules.solve_word_search, unchanged, and checks the final reply's answer."""

import json
import re
from pathlib import Path

from rules import solve_word_search

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
LINE = re.compile(r"(\d+)\D+(\d+)\D+(\d+)\D+(\d+)\W+(NE|NW|SE|SW|N|E|S|W)\.?$", re.I)


def read_puzzle(case, name):
    """(grid rows, word bank in order)."""
    lines = (FILES / case / name).read_text(encoding="utf-8").splitlines()
    bank_at = lines.index("WORD BANK")
    grid = [line.replace(" ", "") for line in lines[:bank_at] if re.fullmatch(r"(?:[A-Z] )*[A-Z]", line)]
    words = [word for line in lines[bank_at + 1:] for word in line.split()]
    return grid, words


def solve(case, name):
    """One line per word bank word, in its order: "WORD: row R col C to row R col C, DIR" or "WORD: not found"."""
    grid, words = read_puzzle(case, name)
    return [f"{w.word}: row {w.start_row} col {w.start_column} to row {w.end_row} col {w.end_column}, {w.direction.value}"
            if w.found else f"{w.word}: not found" for w in solve_word_search(grid, words)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def meaning(line):
    """(WORD, the four numbers and the direction) or (WORD, "not found"); None for a line of neither form."""
    word, _, rest = line.partition(":")
    rest = rest.strip()
    if rest.casefold().rstrip(".") == "not found":
        return word.strip().upper(), "not found"
    match = LINE.search(rest)
    return (word.strip().upper(), (*map(int, match.groups()[:4]), match[5].upper())) if match else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(map(str, map(meaning, lines))) != sorted(map(str, map(meaning, expected))):
        return {"correct": False, "reason": f"the answer key is {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "every word's start, end and direction are right"}
