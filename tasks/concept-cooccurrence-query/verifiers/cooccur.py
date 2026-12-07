"""A case's frequent concept pairs, counted as the student's bundle.load and exact.exact_frequent_pairs count them,
from the case's tagger output and taxonomy instead of the bundled corpus, and the check of a run's answer.

The tagger output is a CSV with columns paper_id, year and concepts (its concept names joined by "; "); the taxonomy
is a CSV with columns concept and broader (the concept it is a narrower term of, or blank).
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass(frozen=True)
class Corpus:
    concepts: tuple[str, ...]
    papers: int
    # Each concept pair occurring together, as indices i < j, and how many papers hold both.
    pair_counts: dict[tuple[int, int], int]


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load(papers: list[list[str]], taxonomy: Path) -> Corpus:
    """The papers' concepts and their pair stream: each paper's distinct concepts, every pair of them except the
    excluded (nested) ones, a paper repeating a concept counting it once."""
    entries = rows(taxonomy)
    concepts = [entry["concept"] for entry in entries]
    if len(set(concepts)) != len(concepts):
        raise ValueError("the taxonomy must hold unique concepts")
    index = {name: i for i, name in enumerate(concepts)}
    excluded = {tuple(sorted((index[entry["broader"]], index[entry["concept"]]))) for entry in entries if entry["broader"]}
    counts: Counter[tuple[int, int]] = Counter()
    for paper in papers:
        held = sorted({index[name] for name in paper})
        counts.update(pair for pair in combinations(held, 2) if pair not in excluded)
    return Corpus(concepts=tuple(concepts), papers=len(papers), pair_counts=dict(counts))


def names(corpus: Corpus, pair: tuple[int, int]) -> tuple[str, str]:
    """A pair of concept indices as concept names in canonical order: the name that sorts first, then the other."""
    a, b = corpus.concepts[pair[0]], corpus.concepts[pair[1]]
    return (a, b) if a < b else (b, a)


def tagged(case: str, name: str, since: int = 0) -> list[list[str]]:
    """The concepts of each paper in case ``case``'s tagger output ``name``, from year ``since`` on."""
    return [
        [concept.strip() for concept in row["concepts"].split(";") if concept.strip()]
        for row in rows(FILES / case / name)
        if int(row["year"]) >= since
    ]


def answer(case: str, papers: list[list[str]], min_count: int) -> list[str]:
    """The skill's answer lines: every pair held by at least ``min_count`` papers, most papers first."""
    corpus = load(papers, FILES / case / "taxonomy.csv")
    pairs = sorted(
        ((count, *names(corpus, pair)) for pair, count in corpus.pair_counts.items() if count >= min_count),
        key=lambda item: (-item[0], item[1], item[2]),
    )
    return [f"Pairs: {len(pairs)}"] + [f"{a} & {b}: {count}" for count, a, b in pairs]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    lines = [re.sub(r"\s*:\s*(\d+)$", r": \1", re.sub(r"\s+", " ", line)) for line in lines]
    for line, want in zip(lines, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every frequent pair is listed with its count, in order"}
