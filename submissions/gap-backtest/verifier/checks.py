"""Checks shared by the tool verifiers. Pure functions of their arguments and the files on disk."""

import json
from pathlib import Path

from .rule import DECIMAL_RULE, gap_set_id, is_gap, nested, parse_decimal

GAPS = "gaps"
COUNTS = "counts"


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def decimals_problem(**texts):
    for name, text in texts.items():
        if parse_decimal(text) is None:
            return f"{name} must be {DECIMAL_RULE}, got {text!r}"
    return None


def read_json(path):
    """The JSON in ``path``, or None when there is no such file."""
    path = Path(path)
    if not path.is_file():
        return None
    return json.loads(path.read_text())


def gap_file(workspace, gap_set):
    return read_json(Path(workspace) / GAPS / f"{gap_set}.json")


def count_file(workspace, gap_set, first_year, last_year):
    return read_json(Path(workspace) / COUNTS / f"{gap_set}.{first_year}-{last_year}.json")


def same_inputs(saved, dataset, first_year, last_year, min_papers, threshold, max_jaccard):
    """Whether a saved gap set is for these inputs; decimals compare by value."""
    return (saved["dataset"], saved["first_year"], saved["last_year"], saved["min_papers"]) == (
        dataset, first_year, last_year, min_papers
    ) and (parse_decimal(saved["threshold"]), parse_decimal(saved["max_jaccard"])) == (
        parse_decimal(threshold), parse_decimal(max_jaccard)
    )


def in_range(counts, corpus_first_year, first_year, last_year):
    """A pair's co-occurrence from first_year to last_year, from its per-year counts; 0 for an empty range."""
    if first_year > last_year:
        return 0
    return sum(counts[first_year - corpus_first_year : last_year - corpus_first_year + 1])


def gap_set_problem(saved):
    """What is wrong with a saved gap set judged by itself, or None: its id, its range, and every gap by the rules."""
    problem = decimals_problem(threshold=saved["threshold"], max_jaccard=saved["max_jaccard"])
    if problem:
        return f"the saved gap set's {problem}"
    threshold, max_jaccard = parse_decimal(saved["threshold"]), parse_decimal(saved["max_jaccard"])
    first, last = saved["first_year"], saved["last_year"]
    corpus_first, corpus_last = saved["corpus_first_year"], saved["corpus_last_year"]
    expected = gap_set_id(saved["dataset"], first, last, saved["min_papers"], threshold, max_jaccard)
    if saved["gap_set_id"] != expected:
        return f"the saved gap set {saved['gap_set_id']!r} should be named {expected!r} for its inputs"
    if not corpus_first <= first <= last <= corpus_last or saved["min_papers"] < 1:
        return f"gap set {expected} has a range or min_papers find_gaps never accepts"
    pairs = [(gap["a"], gap["b"]) for gap in saved["gaps"]]
    if pairs != sorted(set(pairs)):
        return f"gap set {expected} must list unique gaps sorted by a then b"
    if saved["gap_count"] != len(pairs) or saved["related_pairs"] < len(pairs):
        return f"gap set {expected} holds {len(pairs)} gaps: its gap_count or related_pairs disagree"
    for gap in saved["gaps"]:
        a, b, inter, union = gap["a"], gap["b"], gap["intersection"], gap["union"]
        if not a < b or nested(a, b):
            return f"gap ({a!r}, {b!r}) is not two distinct, not nested concepts in canonical order"
        if not 0 <= inter <= union or inter + union < 2 * saved["min_papers"]:
            return f"gap ({a!r}, {b!r}) has sizes {inter} and {union}, impossible for two frequent concepts"
        if not is_gap(inter, union, max_jaccard):
            return f"gap ({a!r}, {b!r}) has Jaccard {inter}/{union}, above max_jaccard {saved['max_jaccard']}"
        counts = gap["together_by_year"]
        if len(counts) != corpus_last - corpus_first + 1 or min(counts) < 0:
            return f"gap ({a!r}, {b!r}) must hold one count of at least 0 per corpus year"
        if in_range(counts, corpus_first, first, last) != inter:
            return f"gap ({a!r}, {b!r}) has intersection {inter}, not its per-year counts' total over the range"
    return None


def count_range_problem(saved, first_year, last_year):
    """What is wrong with a count range for a saved gap set's corpus, or None."""
    first, last = saved["corpus_first_year"], saved["corpus_last_year"]
    if (first_year, last_year) == (last + 1, last) or first <= first_year <= last_year <= last:
        return None
    return f"the range {first_year} to {last_year} is neither within {first} to {last} nor {last + 1} to {last}"


def counts_of(saved, first_year, last_year):
    """Every gap's (a, b, count) over the range, rederived from the saved per-year counts."""
    return [
        (gap["a"], gap["b"], in_range(gap["together_by_year"], saved["corpus_first_year"], first_year, last_year))
        for gap in saved["gaps"]
    ]
