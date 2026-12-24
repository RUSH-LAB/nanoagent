"""The bundled ratings tables, data/<dataset>/ratings.json, read and checked for every tool, and built into the
contract classes the tools return. rules.ratings_problem finds what is wrong and this module raises it: the
verifier judges the table the answer key pinned, and never reads these files."""

from __future__ import annotations

import json
from pathlib import Path

from contract import Dataset, Gap
from plugin.rules import ratings_problem

DATA = Path(__file__).resolve().parent / "data"
KEYS = {"gap_id", "pair", "ratings"}


def load(dataset: Dataset) -> tuple[list[str], list[str], list[dict]]:
    """A table's labels, raters and gaps, as stored, each checked: a malformed file, too few or repeated
    labels, raters repeated or out of order, an unknown rater or label in a rating, or a gap id repeated or
    out of order raises."""
    data = json.loads((DATA / dataset.value / "ratings.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"labels", "raters", "gaps"}:
        raise TypeError(f"{dataset.value}/ratings.json must be {{labels, raters, gaps}}")
    labels, raters, gaps = data["labels"], data["raters"], data["gaps"]
    if not all(isinstance(value, list) for value in (labels, raters, gaps)):
        raise TypeError(f"{dataset.value}/ratings.json: labels, raters and gaps must be lists")
    if not all(isinstance(gap, dict) and set(gap) == KEYS and isinstance(gap["pair"], list) and isinstance(gap["ratings"], dict) for gap in gaps):
        raise TypeError(f"{dataset.value}/ratings.json: every gap must be {{gap_id, pair, ratings}} with a list pair and a ratings map")
    problem = ratings_problem(labels, raters, gaps)
    if problem:
        raise ValueError(f"the {dataset.value} dataset: {problem}")
    return labels, raters, gaps


def gap_list(gaps: list[dict]) -> list[Gap]:
    return [Gap(gap_id=gap["gap_id"], pair=list(gap["pair"]), ratings=dict(gap["ratings"])) for gap in gaps]
