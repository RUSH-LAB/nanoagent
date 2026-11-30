"""exact_emerged_gaps: the gaps by the cutoff, their counts after it and the emerged gaps, the task's reference."""

from __future__ import annotations

from pathlib import Path

from contract import EmergedInput, ExactOutput, MeasuredPair, Pair, PairCount
from plugin.bundle import decimal, gaps_in_range, load, positive, together


def exact_emerged_gaps(given: EmergedInput, workspace: Path) -> ExactOutput:
    positive(given.min_papers, "min_papers")
    positive(given.min_growth, "min_growth")
    threshold = decimal(given.threshold, "threshold")
    max_jaccard = decimal(given.max_jaccard, "max_jaccard")
    corpus = load(given.dataset)
    first, last = corpus.first_year, corpus.last_year
    if not first <= given.cutoff_year <= last:
        raise ValueError(
            f"{given.dataset.value} holds papers from {first} to {last}: cutoff_year must be from {first} to {last},"
            f" got {given.cutoff_year}"
        )
    _, gaps = gaps_in_range(given.dataset, first, given.cutoff_year, given.min_papers, threshold, max_jaccard)
    later = [together(corpus, gap.i, gap.j, given.cutoff_year + 1, last) for gap in gaps]
    return ExactOutput(
        dataset=given.dataset,
        cutoff_year=given.cutoff_year,
        first_year=first,
        last_year=last,
        min_papers=given.min_papers,
        threshold=given.threshold,
        max_jaccard=given.max_jaccard,
        min_growth=given.min_growth,
        concepts=list(corpus.names),
        gaps=[MeasuredPair(a=gap.a, b=gap.b, intersection=gap.intersection, union=gap.union) for gap in gaps],
        later=[PairCount(a=gap.a, b=gap.b, count=count) for gap, count in zip(gaps, later)],
        emerged=[Pair(a=gap.a, b=gap.b) for gap, count in zip(gaps, later) if count >= given.min_growth],
    )
