"""describe_corpus: a bundled corpus's years, its papers per year and its concept count."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from contract import DescribeInput, DescribeOutput, YearPapers
from plugin.bundle import load


def describe_corpus(given: DescribeInput, workspace: Path) -> DescribeOutput:
    corpus = load(given.dataset)
    per_year = Counter(corpus.years)
    return DescribeOutput(
        dataset=given.dataset,
        first_year=corpus.first_year,
        last_year=corpus.last_year,
        papers=len(corpus.years),
        papers_per_year=[
            YearPapers(year=year, papers=per_year[year]) for year in range(corpus.first_year, corpus.last_year + 1)
        ],
        concepts=len(corpus.names),
    )
