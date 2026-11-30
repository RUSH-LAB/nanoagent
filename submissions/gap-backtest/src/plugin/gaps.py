"""find_gaps: every gap in one year range, saved in the workspace as a gap set for count_cooccurrence.

The gap set goes to gaps/<gap_set_id>.json, its id fixed by all inputs. Besides what the tool returns, the file
holds each gap's co-occurrence in every year of the corpus, so the verifier can rederive any count from it.
"""

from __future__ import annotations

from pathlib import Path

from contract import FindGapsInput, FindGapsOutput, MeasuredPair
from plugin.bundle import decimal, gaps_in_range, gaps_path, load, positive, together_by_year, write_json, year_range
from plugin.rule import gap_set_id


def find_gaps(given: FindGapsInput, workspace: Path) -> FindGapsOutput:
    positive(given.min_papers, "min_papers")
    threshold = decimal(given.threshold, "threshold")
    max_jaccard = decimal(given.max_jaccard, "max_jaccard")
    corpus = load(given.dataset)
    year_range(corpus, given.dataset, given.first_year, given.last_year)

    related, gaps = gaps_in_range(
        given.dataset, given.first_year, given.last_year, given.min_papers, threshold, max_jaccard
    )
    gap_set = gap_set_id(given.dataset.value, given.first_year, given.last_year, given.min_papers, threshold, max_jaccard)
    write_json(
        gaps_path(workspace, gap_set),
        {
            "gap_set_id": gap_set,
            "dataset": given.dataset.value,
            "first_year": given.first_year,
            "last_year": given.last_year,
            "min_papers": given.min_papers,
            "threshold": given.threshold,
            "max_jaccard": given.max_jaccard,
            "corpus_first_year": corpus.first_year,
            "corpus_last_year": corpus.last_year,
            "related_pairs": related,
            "gap_count": len(gaps),
            "gaps": [
                {
                    "a": gap.a,
                    "b": gap.b,
                    "intersection": gap.intersection,
                    "union": gap.union,
                    "together_by_year": together_by_year(corpus, gap.i, gap.j),
                }
                for gap in gaps
            ],
        },
    )
    return FindGapsOutput(
        gap_set_id=gap_set,
        first_year=given.first_year,
        last_year=given.last_year,
        related_pairs=related,
        gap_count=len(gaps),
        gaps=[MeasuredPair(a=gap.a, b=gap.b, intersection=gap.intersection, union=gap.union) for gap in gaps],
    )
