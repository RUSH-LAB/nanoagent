"""count_cooccurrence: how many papers of one year range mention both concepts, for every pair of a saved gap set.

The model passes the gap set's id, never its pairs. The range is the model's choice: any range within the corpus,
or the empty range after its last year (first_year = last year + 1, last_year = last year), which counts 0 for
every pair. The counts go to counts/<gap_set_id>.<first_year>-<last_year>.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from contract import CountInput, CountOutput, PairCount
from plugin.bundle import counts_path, gaps_path, load, together, write_json


def count_cooccurrence(given: CountInput, workspace: Path) -> CountOutput:
    corpus = load(given.dataset)
    first, last = corpus.first_year, corpus.last_year
    empty = (given.first_year, given.last_year) == (last + 1, last)
    if not (empty or first <= given.first_year <= given.last_year <= last):
        raise ValueError(
            f"{given.dataset.value} holds papers from {first} to {last}: first_year and last_year must satisfy"
            f" {first} <= first_year <= last_year <= {last}, or be first_year {last + 1} and last_year {last} for the"
            f" empty range after the last year; got {given.first_year} and {given.last_year}"
        )
    path = gaps_path(workspace, given.gap_set_id)
    if not path.is_file():
        raise ValueError(
            f"there is no gap set {given.gap_set_id!r}: pass a gap_set_id find_gaps returned, after calling it"
        )
    saved = json.loads(path.read_text())
    if saved["dataset"] != given.dataset.value:
        raise ValueError(f"gap set {given.gap_set_id} is of {saved['dataset']}: pass dataset {saved['dataset']}")

    index = {name: k for k, name in enumerate(corpus.names)}
    counts = [
        PairCount(
            a=gap["a"],
            b=gap["b"],
            count=together(corpus, index[gap["a"]], index[gap["b"]], given.first_year, given.last_year),
        )
        for gap in saved["gaps"]
    ]
    write_json(
        counts_path(workspace, given.gap_set_id, given.first_year, given.last_year),
        {
            "gap_set_id": given.gap_set_id,
            "dataset": given.dataset.value,
            "first_year": given.first_year,
            "last_year": given.last_year,
            "counts": [{"a": c.a, "b": c.b, "count": c.count} for c in counts],
        },
    )
    return CountOutput(gap_set_id=given.gap_set_id, first_year=given.first_year, last_year=given.last_year, counts=counts)
