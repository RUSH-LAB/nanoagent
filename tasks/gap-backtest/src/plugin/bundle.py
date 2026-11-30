"""The bundled corpora, gaps in a year range, co-occurrence counts, and the names and paths the tools share."""

from __future__ import annotations

import json
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from pathlib import Path

from contract import Dataset
from plugin.rule import DECIMAL_RULE, frequent, is_gap, nested, parse_decimal, similar

DATA = Path(__file__).with_name("data")
GAPS = "gaps"
COUNTS = "counts"


@dataclass(frozen=True)
class Corpus:
    names: tuple[str, ...]
    embeddings: tuple[tuple[int, ...], ...]
    norms: tuple[int, ...]
    # Each concept's papers: sorted 0-based indices into the dataset's paper list.
    papers: tuple[tuple[int, ...], ...]
    # Each paper's publication year, by paper index.
    years: tuple[int, ...]

    @property
    def first_year(self) -> int:
        return min(self.years)

    @property
    def last_year(self) -> int:
        return max(self.years)


@dataclass(frozen=True)
class Gap:
    """A gap in a year range: its concept indices, its names in canonical order, and its exact sizes there."""

    i: int
    j: int
    a: str
    b: str
    intersection: int
    union: int


@cache
def load(dataset: Dataset) -> Corpus:
    raw = json.loads((DATA / f"{dataset.value}.json").read_text())
    concepts = raw["concepts"]
    names = tuple(concept["name"] for concept in concepts)
    if len(set(names)) != len(names):
        raise ValueError(f"{dataset.value} must hold unique concepts")
    embeddings = tuple(tuple(concept["embedding"]) for concept in concepts)
    norms = tuple(sum(x * x for x in vector) for vector in embeddings)
    if not all(norms):
        raise ValueError(f"{dataset.value} holds a zero embedding, whose cosine is undefined")
    papers = tuple(tuple(concept["papers"]) for concept in concepts)
    years = tuple(raw["paper_years"])
    if len(years) != len(raw["paper_ids"]) or not years:
        raise ValueError(f"{dataset.value} must give every paper a year")
    for name, held in zip(names, papers):
        if list(held) != sorted(set(held)) or (held and not 0 <= held[0] <= held[-1] < len(years)):
            raise ValueError(f"{dataset.value} concept {name!r} must list distinct sorted paper indices in range")
    return Corpus(names=names, embeddings=embeddings, norms=norms, papers=papers, years=years)


@cache
def similar_pairs(dataset: Dataset, threshold: Fraction) -> tuple[tuple[int, int], ...]:
    """Every pair of distinct concepts, by index, that are similar and not nested; years do not change it."""
    corpus = load(dataset)
    found = []
    for i in range(len(corpus.names)):
        for j in range(i + 1, len(corpus.names)):
            dot = sum(u * v for u, v in zip(corpus.embeddings[i], corpus.embeddings[j]))
            if similar(dot, corpus.norms[i], corpus.norms[j], threshold) and not nested(
                corpus.names[i], corpus.names[j]
            ):
                found.append((i, j))
    return tuple(found)


def in_range(corpus: Corpus, concept: int, first_year: int, last_year: int) -> set[int]:
    """The concept's papers published from first_year to last_year inclusive."""
    return {p for p in corpus.papers[concept] if first_year <= corpus.years[p] <= last_year}


def gaps_in_range(
    dataset: Dataset, first_year: int, last_year: int, min_papers: int, threshold: Fraction, max_jaccard: Fraction
) -> tuple[int, list[Gap]]:
    """How many pairs are related in the range, and its gaps sorted by (a, b): two distinct concepts, each in at
    least min_papers papers of the range, similar, not nested, with Jaccard of their range paper sets at most
    max_jaccard."""
    corpus = load(dataset)
    held = [in_range(corpus, k, first_year, last_year) for k in range(len(corpus.names))]
    related, gaps = 0, []
    for i, j in similar_pairs(dataset, threshold):
        if not (frequent(len(held[i]), min_papers) and frequent(len(held[j]), min_papers)):
            continue
        related += 1
        inter = len(held[i] & held[j])
        union = len(held[i]) + len(held[j]) - inter
        if is_gap(inter, union, max_jaccard):
            a, b = sorted((corpus.names[i], corpus.names[j]))
            gaps.append(Gap(i=i, j=j, a=a, b=b, intersection=inter, union=union))
    gaps.sort(key=lambda gap: (gap.a, gap.b))
    return related, gaps


def together(corpus: Corpus, i: int, j: int, first_year: int, last_year: int) -> int:
    """How many papers from first_year to last_year mention both concepts; 0 for an empty range."""
    return len(in_range(corpus, i, first_year, last_year) & set(corpus.papers[j]))


def together_by_year(corpus: Corpus, i: int, j: int) -> list[int]:
    """How many papers mention both concepts, for each year from the corpus's first to its last."""
    counts = [0] * (corpus.last_year - corpus.first_year + 1)
    for p in set(corpus.papers[i]) & set(corpus.papers[j]):
        counts[corpus.years[p] - corpus.first_year] += 1
    return counts


def decimal(text: str, name: str) -> Fraction:
    value = parse_decimal(text)
    if value is None:
        raise ValueError(f"{name} must be {DECIMAL_RULE}, got {text!r}")
    return value


def positive(value: int, name: str) -> None:
    if value < 1:
        raise ValueError(f"{name} must be at least 1, got {value}: copy it from the task input")


def year_range(corpus: Corpus, dataset: Dataset, first_year: int, last_year: int) -> None:
    """Refuse a range that is not first_year <= last_year within the corpus's years."""
    first, last = corpus.first_year, corpus.last_year
    if not first <= first_year <= last_year <= last:
        raise ValueError(
            f"{dataset.value} holds papers from {first} to {last}: first_year and last_year must satisfy"
            f" {first} <= first_year <= last_year <= {last}, got {first_year} and {last_year}"
        )


def gaps_path(workspace: Path, gap_set: str) -> Path:
    return workspace / GAPS / f"{gap_set}.json"


def counts_path(workspace: Path, gap_set: str, first_year: int, last_year: int) -> Path:
    return workspace / COUNTS / f"{gap_set}.{first_year}-{last_year}.json"


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) + "\n")
